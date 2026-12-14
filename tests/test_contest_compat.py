"""Exercise shared FastMCP and the frozen Core catalog at the same boundary."""

import importlib.util
import sqlite3
import sys
import tempfile
import unittest
from collections import Counter
from contextlib import closing
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

from chiron.core import timestamp
from chiron.opportunities import OpportunityStore

SDK = importlib.util.find_spec("mcp") is not None
if SDK:
    deploy = Path(__file__).resolve().parents[1] / "deploy"
    paths = [str(deploy / folder) for folder in ("be-my-agent", "contest042", "contest_scan")]
    with patch.object(sys, "path", paths + sys.path):
        import httpx
        from catalog042 import catalog
        from compat import create_app, project
        from contracts_compat import PUBLIC_TOOL_CONTRACTS
        from managed_compat import ManagedIngress
        from seed_compat import seed
        from seed_scanner import seed as seed_scanner
        from starlette.responses import JSONResponse
        from verify_compat import verify


@unittest.skipUnless(SDK, "MCP test dependencies are optional")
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

    def test_qualifications_are_recorded_without_new_primary_sources(self):
        data = self.root / "qualified"
        seed(data)
        store = OpportunityStore(data, read_only=True)
        catalog_rows = {key: row for key, (row, _) in catalog().items()}
        rows = store.search(limit=15)["items"]
        self.assertEqual(len(rows), 15)
        self.assertEqual(store.coverage()["publisher_sources_with_scan"], 13)
        self.assertEqual(
            Counter(row["last_observed_at"] for row in rows),
            {
                timestamp("2026-12-04T18:58:00+09:00"): 2,
                timestamp("2026-12-05T13:28:03+09:00"): 5,
                timestamp("2026-12-09T15:30:09+09:00"): 8,
            },
        )
        by_url = {row["official_url"]: row for row in rows}
        for alias, field, method in (
            ("5843608003", "deadline_at", "official-contest-snapshot-cross-referenced-year"),
            ("142523", "starts_at", "official-contest-snapshot-conflicting-weekday"),
        ):
            with self.subTest(notice_id=alias):
                url = catalog_rows[alias]["official_url"]
                evidence = by_url[url]["evidence"][field]
                self.assertEqual(evidence["status"], "PARTIAL")
                self.assertEqual(evidence["method"], method)
                self.assertEqual(evidence["url"], url)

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
                        transport=httpx.ASGITransport(app=app),
                        base_url="http://127.0.0.1:8000",
                    ) as client,
                ):
                    self.assertEqual((await client.get("/healthz")).status_code, 200)
                    self.assertEqual((await client.get("/readyz")).status_code, 503)
                    response = await client.post(
                        "/mcp",
                        headers={"Accept": "application/json, text/event-stream"},
                        json={
                            "jsonrpc": "2.0",
                            "id": "ordinary-ping",
                            "method": "ping",
                        },
                    )
                    self.assertEqual(response.status_code, 503)
                    self.assertEqual(response.json(), {"error": "NOT_READY"})

    async def test_tool_list_projects_only_audited_public_contracts(self):
        expected = list(PUBLIC_TOOL_CONTRACTS.values())
        synthetic = {"tools": deepcopy(expected), "_meta": {"instance": "test fixture"}}
        entry = synthetic["tools"][0]
        entry.update(
            {
                "title": "Internal display label",
                "description": "Internal tool documentation",
                "icons": [{"src": "https://example.com/internal-icon.svg"}],
                "execution": {"taskSupport": "forbidden"},
                "_meta": {"deployment": "test fixture"},
            }
        )
        entry["annotations"]["title"] = "Internal annotation label"
        entry["inputSchema"]["properties"]["category"]["title"] = "Internal schema label"

        async def app(scope, receive, send):
            await receive()
            await JSONResponse({"jsonrpc": "2.0", "id": "ordinary-list", "result": synthetic})(
                scope,
                receive,
                send,
            )

        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=ManagedIngress(app, project)),
            base_url="http://127.0.0.1:8000",
        ) as client:
            response = await client.post(
                "/mcp",
                json={
                    "jsonrpc": "2.0",
                    "id": "ordinary-list",
                    "method": "tools/list",
                },
            )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "jsonrpc": "2.0",
                "id": "ordinary-list",
                "result": {"tools": expected},
            },
        )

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
                response = project(
                    {"method": "tools/list"},
                    {
                        "jsonrpc": "2.0",
                        "id": "ordinary-list",
                        "result": result,
                    },
                )
                self.assertEqual(
                    response,
                    {
                        "jsonrpc": "2.0",
                        "id": "ordinary-list",
                        "error": {"code": -32603, "message": "Request unavailable."},
                    },
                )
