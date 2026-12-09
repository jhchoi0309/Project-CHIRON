"""Exercise shared FastMCP and the frozen Core catalog at the same boundary."""

import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

import httpx
from compat import create_app
from seed_compat import seed
from seed_scanner import seed as seed_scanner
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
