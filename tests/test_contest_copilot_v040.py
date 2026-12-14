"""Test the public Copilot boundary against the Core's real synthetic flow."""

import importlib.util
import json
import unittest
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

from chiron.application_render import ApplicationFontUnavailable, require_renderers
from chiron.core import ChironError

_MODULE_PATH = Path(__file__).resolve().parents[1] / "deploy/be-my-agent/copilot_v040.py"
_SPEC = importlib.util.spec_from_file_location("contest_copilot_v040", _MODULE_PATH)
copilot = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(copilot)


class ContestCopilot(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict("os.environ", CHIRON_FREEZE="1")
        self.env.start()
        self.addCleanup(self.env.stop)
        request = patch("chiron.job_intake.PublicHTTPS.get", side_effect=AssertionError("network"))
        request.start()
        self.addCleanup(request.stop)

    def test_same_portfolio_selects_four_prompt_specific_experiences(self):
        # Core-only runs cover this flow without optional document dependencies.
        missing = ChironError("DOCUMENT_RENDERERS_REQUIRED", "Optional renderers absent")
        with (
            patch("chiron.application_render.require_renderers", side_effect=missing),
            ThreadPoolExecutor(max_workers=2) as workers,
        ):
            quality, support = workers.map(
                copilot.prepare_application_demo, ("quality_engineer", "customer_support")
            )
        self.assertNotEqual(quality["draft_sha256"], support["draft_sha256"])
        self.assertEqual(
            [[q["experience_id"] for q in r["questions"]] for r in (quality, support)],
            [
                ["payment_api_release", "incident_reproduction"],
                ["support_triage", "guide_accessibility"],
            ],
        )
        for scenario, response in zip(
            ("quality_engineer", "customer_support"), (quality, support), strict=True
        ):
            self.assertTrue(response["synthetic"])
            self.assertEqual(response["scenario"], scenario)
            self.assertTrue(response["user_review_required"])
            self.assertEqual(response["files"]["status"], "unavailable")
            self.assertEqual(response["files"]["records"], [])
            self.assertFalse(response["files"]["download_supported"])
            self.assertEqual(
                response["document_kinds"], ["cover_letter", "experience", "portfolio", "resume"]
            )
            for q, expected in zip(
                response["questions"],
                (("q1", "characters", 500), ("q2", "utf8_bytes", 1500)),
                strict=True,
            ):
                self.assertEqual(set(q), {"id", "experience_id", "length"})
                length = q["length"]
                self.assertEqual((q["id"], length["unit"], length["maximum"]), expected)
                self.assertGreater(length["current"], 0)
                self.assertLessEqual(length["current"], length["maximum"])
            self.assertNotIn("private.sqlite3", json.dumps(response))

    def test_document_metadata_matches_real_packet_without_exposing_paths(self):
        # Enforce rendering on the release-host smoke, which provides Korean fonts.
        try:
            require_renderers()
        except ChironError as exc:
            self.skipTest(str(exc))
        capture = {}
        public_files = copilot._files

        def inspect_files(prepared, folder):
            capture.update(prepared)
            records = public_files(prepared, folder)
            for original, exposed in zip(prepared["documents"], records, strict=True):
                content = Path(original["path"]).read_bytes()
                self.assertEqual(exposed["sha256"], sha256(content).hexdigest())
                self.assertEqual(exposed["size_bytes"], len(content))
                self.assertTrue(
                    content.startswith(b"%PDF-" if exposed["format"] == "pdf" else b"PK")
                )
            return records

        with patch.object(copilot, "_files", side_effect=inspect_files):
            response = copilot.prepare_application_demo("quality_engineer")
        if "APPLICATION_FONT_UNAVAILABLE" in capture["issues"]:
            self.skipTest("No embeddable Korean font available")
        self.assertEqual(capture["state"], "DOCUMENTS_VERIFIED")
        self.assertEqual(capture["issues"], [])
        self.assertFalse(response["files"]["download_supported"])
        self.assertEqual(response["files"]["status"], "generated_ephemerally")
        files = response["files"]["records"]
        self.assertEqual(len(files), 8)
        self.assertEqual({f["format"] for f in files}, {"pdf", "docx"})
        for entry in files:
            self.assertEqual(len(entry["sha256"]), 64)
            self.assertGreater(entry["size_bytes"], 0)
            self.assertEqual(set(entry), {"kind", "format", "sha256", "size_bytes"})

    def test_review_rejects_numeric_drift_and_accepts_only_fixed_actions(self):
        with patch(
            "chiron.application_render.require_renderers", side_effect=ApplicationFontUnavailable
        ):
            response = copilot.prepare_application_demo("quality_engineer")
        digest = response["draft_sha256"]
        for action, disposition in (("polish_tone", "verified"), ("alter_number", "rejected")):
            review = copilot.review_demo_writing("quality_engineer", digest, action)
            self.assertEqual(
                review,
                {
                    "scenario": "quality_engineer",
                    "synthetic": True,
                    "draft_sha256": digest,
                    "action": action,
                    "question_id": "q1",
                    "disposition": disposition,
                    "applied": False,
                    "user_review_required": True,
                },
            )
        with self.assertRaises(ValueError):
            copilot.review_demo_writing("customer_support", digest, "polish_tone")
        marker = "COPILOT_TEST_VALUE_C135"
        with self.assertRaises(ValueError) as error:
            copilot.review_demo_writing("quality_engineer", digest, marker)
        self.assertNotIn(marker, str(error.exception))
        with self.assertRaises(ValueError):
            copilot.prepare_application_demo(marker)
