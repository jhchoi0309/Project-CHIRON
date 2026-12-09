"""The approved seven-tool surface and the expanded public snapshot."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from catalog_seven import seed
from verify_seven import verify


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
