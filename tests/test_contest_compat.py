"""Exercise shared FastMCP and the frozen Core catalog at the same boundary."""

import sqlite3
import tempfile
import unittest
from collections import Counter
from contextlib import closing
from pathlib import Path

import httpx
from catalog042 import catalog
from compat import create_app
from seed_compat import seed
from seed_scanner import seed as seed_scanner
from verify_compat import verify

from chiron.core import timestamp
from chiron.opportunities import OpportunityStore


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
        self.assertEqual(Counter(row["last_observed_at"] for row in rows), {
            timestamp("2026-12-04T18:58:00+09:00"): 2,
            timestamp("2026-12-05T13:28:03+09:00"): 5,
            timestamp("2026-12-09T15:30:09+09:00"): 8,
        })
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
