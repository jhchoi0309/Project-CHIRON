"""Verify the read-only scanner and exact public catalog on a real MCP client."""

import asyncio
import importlib.util
import json
import sys
import tempfile
import unittest
from contextlib import asynccontextmanager
from hashlib import sha256
from itertools import permutations
from pathlib import Path
from unittest.mock import patch

SDK = importlib.util.find_spec("mcp") is not None
if SDK:
    deploy = Path(__file__).resolve().parents[1] / "deploy"
    paths = [str(deploy / folder) for folder in ("be-my-agent", "contest042", "contest_scan")]
    with patch.object(sys, "path", paths + sys.path):
        import httpx
        from catalog042 import catalog
        from mcp import ClientSession
        from mcp.client.streamable_http import streamable_http_client
        from scanner import PublicSnapshot, create_app
        from seed_scanner import seed
        from verify_scanner import TOOLS, deadline_order, verify_session

BASE_URL = "http://127.0.0.1"


@asynccontextmanager
async def lifespan(app):
    commands = asyncio.Queue()
    replies = asyncio.Queue()
    running = asyncio.create_task(app({"type": "lifespan"}, commands.get, replies.put))
    try:
        await commands.put({"type": "lifespan.startup"})
        started = await asyncio.wait_for(replies.get(), 5)
        if started["type"] != "lifespan.startup.complete":
            raise RuntimeError("Scanner startup failed")
        try:
            yield
        finally:
            await commands.put({"type": "lifespan.shutdown"})
            stopped = await asyncio.wait_for(replies.get(), 5)
            if stopped["type"] != "lifespan.shutdown.complete":
                raise RuntimeError("Scanner shutdown failed")
    finally:
        if not running.done():
            running.cancel()
        await asyncio.gather(running, return_exceptions=True)


def file_fingerprints(path):
    return {item.name: sha256(item.read_bytes()).hexdigest() for item in path.iterdir()}


@unittest.skipUnless(SDK, "MCP test dependencies are optional")
class ContestScannerTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.data_dir = Path(self.temp.name) / "catalog"
        seed(self.data_dir)
        self.app = create_app(self.data_dir)
        self.stack = lifespan(self.app)
        await self.stack.__aenter__()
        self.addAsyncCleanup(self.stack.__aexit__, None, None, None)
        self.client = httpx.AsyncClient(
            transport=httpx.ASGITransport(app=self.app),
            timeout=15,
            trust_env=False,
        )
        self.addAsyncCleanup(self.client.aclose)

    async def test_complete_read_only_catalog_over_mcp_sdk(self):
        original = file_fingerprints(self.data_dir)
        self.assertEqual(set(original), {"public.sqlite3"})
        async with (
            streamable_http_client(BASE_URL + "/mcp", http_client=self.client) as (
                reader,
                writer,
                _,
            ),
            ClientSession(reader, writer) as session,
        ):
            summary = await verify_session(session)
        self.assertEqual(summary["successful_calls"], 27)
        self.assertEqual(file_fingerprints(self.data_dir), original)

    async def test_managed_routes_and_unsupported_operation(self):
        for path in ("/", "/healthz", "/readyz"):
            response = await self.client.get(BASE_URL + path)
            self.assertEqual(response.status_code, 200, path)
        self.assertEqual((await self.client.get(BASE_URL + "/mcp/personal")).status_code, 404)
        async with (
            streamable_http_client(BASE_URL + "/", http_client=self.client) as (reader, writer, _),
            ClientSession(reader, writer) as session,
        ):
            await session.initialize()
            definitions = (await session.list_tools()).tools
            self.assertEqual({item.name for item in definitions}, TOOLS)
            result = await session.call_tool("export_report", {})
            self.assertTrue(result.isError)
            self.assertNotIn("export_report", json.dumps(result.model_dump()))
            self.assertFalse((await session.call_tool("get_coverage", {})).isError)

    def test_all_snapshot_facts_and_comparisons_match_reviewed_data(self):
        snapshot = PublicSnapshot(self.data_dir)
        original = catalog()
        self.assertEqual(set(snapshot.records), set(original))
        for notice_id, (original_record, requirement_codes) in original.items():
            with self.subTest(notice_id=notice_id):
                stored = snapshot.records[notice_id]
                self.assertEqual(
                    {key: value for key, value in stored.items() if key != "requirements"},
                    original_record,
                )
                output = snapshot.evidence(notice_id)
                self.assertEqual(
                    tuple(item["code"] for item in output["requirements"]), requirement_codes
                )
                deadline = output["field_evidence"]["application_deadline"]
                self.assertEqual(deadline["value"], original_record["application_deadline"])
                self.assertEqual(deadline["status"], "RECORDED")
                obligation = output["field_evidence"]["documents_and_consent_deadline"]
                self.assertEqual(
                    obligation["value"], original_record["documents_and_consent_deadline"]
                )
                if obligation["value"] is None:
                    self.assertEqual(obligation["status"], "UNVERIFIED")
        comparisons = tuple(permutations(sorted(original), 2))
        for first, second in comparisons:
            left, right = original[first][0], original[second][0]
            result = snapshot.compare([first, second])
            self.assertEqual(result["comparison"], deadline_order(left, right))
            self.assertEqual([item["notice_id"] for item in result["items"]], [first, second])
        self.assertEqual(len(comparisons), 210)
