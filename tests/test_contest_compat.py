"""Exercise shared FastMCP and the frozen Core catalog at the same boundary."""

import sqlite3
import tempfile
import unittest
from contextlib import closing
from copy import deepcopy
from pathlib import Path

import httpx
from compat import create_app, project
from contracts_compat import PUBLIC_TOOL_CONTRACTS
from managed_compat import ManagedIngress
from seed_compat import seed
from seed_scanner import seed as seed_scanner
from starlette.responses import JSONResponse
from verify_compat import verify


class ContestCompatTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)

    async def test_sdk_contract_and_read_only_database(self):
        data = self.root / "core"
        seed(data)
        result = await verify(data, tcp=False)
        self.assertEqual(result["successful_calls"], 27)
        self.assertEqual(result["frozen_deadline_pairs"], 210)
        self.assertEqual(result["validated_tool_errors"], 3)

    async def test_required_core_observations_at_readiness_and_mcp_route(self):
        legacy = self.root / "legacy"
        seed_scanner(legacy)
        core = self.root / "core"
        seed(core)
        with closing(sqlite3.connect(core / "public.sqlite3")) as db, db:
            db.execute("DELETE FROM observations")
        for data in (legacy, core):
            with self.subTest(data=data.name):
                app = create_app(data)
                async with (
                    app.public_app.router.lifespan_context(app.public_app),
                    httpx.AsyncClient(
                        transport=httpx.ASGITransport(app=app), base_url="http://127.0.0.1:8000",
                    ) as client,
                ):
                    self.assertEqual((await client.get("/healthz")).status_code, 200)
                    self.assertEqual((await client.get("/readyz")).status_code, 503)
                    response = await client.post(
                        "/mcp", headers={"Accept": "application/json, text/event-stream"}, json={
                            "jsonrpc": "2.0", "id": "ordinary-ping", "method": "ping",
                        },
                    )
                    self.assertEqual(response.status_code, 503)
                    self.assertEqual(response.json(), {"error": "NOT_READY"})

    async def test_tool_list_projects_only_audited_public_contracts(self):
        expected = list(PUBLIC_TOOL_CONTRACTS.values())
        synthetic = {"tools": deepcopy(expected), "_meta": {"instance": "test fixture"}}
        entry = synthetic["tools"][0]
        entry.update({
            "title": "Internal display label",
            "description": "Internal tool documentation",
            "icons": [{"src": "https://example.com/internal-icon.svg"}],
            "execution": {"taskSupport": "forbidden"},
            "_meta": {"deployment": "test fixture"},
        })
        entry["annotations"]["title"] = "Internal annotation label"
        entry["inputSchema"]["properties"]["category"]["title"] = "Internal schema label"

        async def app(scope, receive, send):
            await receive()
            await JSONResponse({"jsonrpc": "2.0", "id": "ordinary-list", "result": synthetic})(
                scope, receive, send,
            )

        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=ManagedIngress(app, project)),
            base_url="http://127.0.0.1:8000",
        ) as client:
            response = await client.post("/mcp", json={
                "jsonrpc": "2.0", "id": "ordinary-list", "method": "tools/list",
            })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {
            "jsonrpc": "2.0", "id": "ordinary-list", "result": {"tools": expected},
        })

    def test_tool_list_fails_closed_if_the_inventory_or_contract_varies(self):
        tools = list(PUBLIC_TOOL_CONTRACTS.values())
        broadened = deepcopy(tools)
        broadened[0]["inputSchema"]["additionalProperties"] = True
        changed_execution = deepcopy(tools)
        changed_execution[0]["execution"] = {"taskSupport": "optional"}
        for result in (
            {"tools": tools[:-1]},
            {"tools": [*tools, tools[0]]},
            {"tools": broadened},
            {"tools": changed_execution},
            {"tools": tools, "nextCursor": "another-page"},
        ):
            with self.subTest(result=result.keys()):
                response = project({"method": "tools/list"}, {
                    "jsonrpc": "2.0", "id": "ordinary-list", "result": result,
                })
                self.assertEqual(response, {
                    "jsonrpc": "2.0", "id": "ordinary-list",
                    "error": {"code": -32603, "message": "Request unavailable."},
                })
