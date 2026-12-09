"""The approved seven-tool surface and the expanded public snapshot."""

import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from catalog_seven import seed
from verify_seven import verify

from chiron.service import Chiron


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
                        source_id=daangn, closing_by="2026-12-13", clock=clock,
                    )["items"],
                    [],
                )
                self.assertEqual(
                    len(chiron.search_opportunities(
                        source_id=skku, closing_by="2026-12-14", clock=clock,
                    )["items"]),
                    1,
                )
