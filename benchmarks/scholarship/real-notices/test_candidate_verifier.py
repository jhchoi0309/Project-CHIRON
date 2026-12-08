"""candidate_verifier.py 검사. 실행: python -m unittest benchmarks/scholarship/real-notices/test_candidate_verifier.py"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import candidate_verifier as cv  # noqa: E402

QUOTE = "직전학기 평점평균 3.0점 이상인 학생(4.5점 만점), 학자금 지원구간 8구간 이내"
GPA = {"kind": "gpa", "period": "previous_term", "op": "gte", "value": "3.0", "scale": "4.5"}
AID = {"kind": "aid_bracket", "op": "lte", "value": 8}


def recording(rule):
    claim = {
        "segment_id": "s1",
        "role": "required",
        "program": None,
        "quote": QUOTE,
        "locator": "text line 1",
        "rule": rule,
    }
    return {"records": {"n1": {"proposal": {"claims": [claim]}}}}


def gold(rule):
    return {"cases": [{"id": "n1", "fields": {"required_rule": {"value": rule}}}]}


class CandidateVerifier(unittest.TestCase):
    def test_grounded_agreeing_candidates_are_verified_not_decided(self):
        rule = {"operator": "all", "conditions": [GPA, AID]}
        out = cv.verify(recording(rule), recording(rule), gold(rule))
        self.assertEqual(out["verified_rate"]["numerator"], 2)
        self.assertEqual(out["verified_precision_vs_gold"]["ratio"], 1.0)
        self.assertTrue(all(r["status"] == "CANDIDATE_VERIFIED" for r in out["rows"]))
        self.assertNotIn("ELIGIBLE", str(out["rows"]))

    def test_number_absent_from_quote_is_rejected(self):
        wrong = dict(GPA, value="3.5")
        out = cv.verify(recording(wrong))
        self.assertEqual(out["rows"][0]["status"], "CANDIDATE_REJECTED")
        self.assertIn("not_in_quote", out["rejection_reasons"])

    def test_invented_scale_or_term_is_rejected(self):
        out = cv.verify(recording(dict(AID, term="2026-2")))
        self.assertIn("not_in_quote:2026", out["rows"][0]["problems"])

    def test_two_runs_must_agree(self):
        out = cv.verify(recording(GPA), recording(AID))
        self.assertEqual(out["rows"][0]["problems"], ["runs_disagree"])

    def test_unparsed_is_not_a_candidate(self):
        out = cv.verify(recording({"kind": "unparsed", "value": "가정형편"}))
        self.assertEqual((out["candidates"], out["unparsed_leaves"]), (0, 1))


if __name__ == "__main__":
    unittest.main()
