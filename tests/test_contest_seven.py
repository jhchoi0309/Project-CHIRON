"""The approved seven-tool surface and the expanded public snapshot."""

import importlib.util
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from chiron.service import Chiron

SDK = importlib.util.find_spec("mcp") is not None
if SDK:
    deploy = Path(__file__).resolve().parents[1] / "deploy"
    paths = [
        str(deploy / folder)
        for folder in ("be-my-agent", "contest042", "contest_scan", "contest_seven")
    ]
    with patch.object(sys, "path", paths + sys.path):
        import httpx
        from catalog_seven import seed
        from managed_compat import ManagedIngress
        from starlette.responses import JSONResponse
        from verify_seven import verify


@unittest.skipUnless(SDK, "MCP test dependencies are optional")
class ContestSevenTests(unittest.IsolatedAsyncioTestCase):
    async def test_frozen_build5_contract_and_new_catalog_together(self):
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory) / "public-data"
            seed(data)
            with patch.dict("os.environ", {"CHIRON_FREEZE": "1"}):
                result = await verify(data)
        self.assertEqual(result["tools"], 7)
        self.assertEqual(result["official_notices"], 15)
        self.assertEqual(result["legacy_cases"], 28)
        self.assertTrue(result["database_unchanged"])

    def test_closing_by_uses_verified_deadline_with_partial_date_notes(self):
        clock = datetime.fromisoformat("2026-12-09T12:00:00+09:00")
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory) / "public-data"
            seed(data)
            with patch.dict("os.environ", {"CHIRON_FREEZE": "1"}):
                chiron = Chiron(data, public_read_only=True)
                daangn = "snapshot:daangn:20261205"
                skku = "snapshot:skku:20261205"
                self.assertEqual(len(chiron.search_opportunities(source_id=daangn)["items"]), 1)
                self.assertEqual(
                    chiron.search_opportunities(
                        source_id=daangn,
                        closing_by="2026-12-13",
                        clock=clock,
                    )["items"],
                    [],
                )
                self.assertEqual(
                    len(
                        chiron.search_opportunities(
                            source_id=skku,
                            closing_by="2026-12-14",
                            clock=clock,
                        )["items"]
                    ),
                    1,
                )

    async def test_response_limit_applies_after_projection_in_utf8_bytes(self):
        async def app(scope, receive, send):
            await receive()
            await JSONResponse({"jsonrpc": "2.0", "id": 1, "result": {}})(scope, receive, send)

        projected = {"jsonrpc": "2.0", "id": 1, "result": {"title": "공고"}}
        size = len(JSONResponse(projected).body)
        for limit, status in ((None, 200), (size, 200), (size - 1, 503)):
            with self.subTest(limit=limit):
                ingress = ManagedIngress(app, lambda *_: projected, response_limit=limit)
                async with httpx.AsyncClient(
                    transport=httpx.ASGITransport(app=ingress),
                    base_url="http://127.0.0.1:8000",
                ) as client:
                    response = await client.post("/mcp", json={"jsonrpc": "2.0", "id": 1})
                self.assertEqual(response.status_code, status)
                self.assertEqual(
                    response.json(), projected if status == 200 else {"error": "RESPONSE_LIMIT"}
                )
