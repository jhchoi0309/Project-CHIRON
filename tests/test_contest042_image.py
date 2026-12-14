"""Validate the inventory comparison independently of a live Linux container."""

import unittest

from scripts.verify_contest042_image import DEBIAN, PYTHON, debian_versions, python_versions


class ImageEvidence(unittest.TestCase):
    def setUp(self):
        self.versions = dict.fromkeys(DEBIAN, "1.2-3+deb13u2")
        self.rows = [f"{name} 1.2-3 {version}" for name, version in self.versions.items()]

    def test_exact_inventory(self):
        result = debian_versions("\n".join(self.rows), self.versions)
        self.assertEqual(result["libssl3t64"]["before"], "1.2-3")
        self.assertEqual(result["libsqlite3-0"]["installed"], "1.2-3+deb13u2")
        self.assertEqual(python_versions(PYTHON.items(), []), PYTHON)

    def test_incomplete_ambiguous_or_stale_debian_inventory(self):
        for rows, installed in (
            (self.rows[:-1], self.versions),
            (self.rows + self.rows[:1], self.versions),
            (self.rows, self.versions | {"libssl3t64": "1.2-3"}),
            (self.rows, self.versions | {"unrelated": "1.2-3"}),
            (["zlib1g 1.2-3 (none)"], {"zlib1g": "(none)"}),
        ):
            with self.assertRaises(ValueError):
                debian_versions("\n".join(rows), installed)

    def test_python_installers_versions_and_duplicates(self):
        packages = list(PYTHON.items())
        for rows, tools in (
            (packages + [("setuptools", "1")], []),
            (packages + [packages[0]], []),
            (packages, ["ensurepip"]),
            (packages, ["bootstrap.whl"]),
            (packages[:-1], []),
            ((PYTHON | {"h11": "0.1"}).items(), []),
        ):
            with self.assertRaises(ValueError):
                python_versions(rows, tools)
