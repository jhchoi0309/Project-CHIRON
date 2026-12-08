"""rule_metrics.py 검사. 실행: python -m unittest benchmarks/scholarship/real-notices/test_rule_metrics.py"""

import copy
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rule_metrics  # noqa: E402

RULE = {
    "operator": "all",
    "conditions": [
        {"kind": "enrollment", "value": "enrolled"},
        {"kind": "gpa", "period": "previous_term", "op": "gte", "value": "3.0"},
        {"kind": "aid_bracket", "op": "lte", "value": 8},
        {"operator": "not", "conditions": [{"kind": "unparsed", "value": "초과학기생"}]},
    ],
}


def gold(rule=RULE):
    return {"cases": [{"id": "n1", "fields": {"required_rule": {"value": rule}}}]}


def prediction(rule, as_string=False):
    value = json.dumps(rule, ensure_ascii=False) if as_string else rule
    field = None if rule is None else {"value": value}
    return {"records": {"n1": {"fields": {"required_rule": field} if field else {}}}}


def ratio(result, name):
    r = result[name]
    return r["numerator"], r["denominator"]


class RuleMetrics(unittest.TestCase):
    def test_gold_against_itself_is_perfect(self):
        for as_string in (False, True):
            with self.subTest(as_string=as_string):
                out = rule_metrics.score(prediction(RULE, as_string), gold())
                self.assertEqual(ratio(out, "supported_condition_omission_rate"), (0, 3))
                self.assertEqual(ratio(out, "unsupported_condition_ratio"), (1, 4))
                self.assertEqual(ratio(out, "condition_value_match_rate"), (3, 3))
                self.assertEqual(ratio(out, "structure_match_rate"), (1, 1))
                self.assertEqual(ratio(out, "operator_match_rate"), (2, 2))

    def test_found_condition_with_wrong_value_is_not_an_omission_of_kind(self):
        wrong = copy.deepcopy(RULE)
        wrong["conditions"][1]["value"] = "3.5"
        out = rule_metrics.score(prediction(wrong), gold())
        self.assertEqual(ratio(out, "supported_condition_omission_rate"), (1, 3))
        self.assertEqual(ratio(out, "condition_value_match_rate"), (2, 3))
        self.assertEqual(out["condition_value_by_kind"]["gpa"]["found"], 1)
        self.assertEqual(ratio(out, "structure_match_rate"), (1, 1))

    def test_different_period_is_a_different_kind(self):
        other = copy.deepcopy(RULE)
        other["conditions"][1]["period"] = "cumulative"
        out = rule_metrics.score(prediction(other), gold())
        self.assertEqual(out["condition_value_by_kind"]["gpa"]["found"], 0)
        self.assertEqual(ratio(out, "condition_value_match_rate"), (2, 2))

    def test_flattened_negation_breaks_structure_and_path(self):
        flat = copy.deepcopy(RULE)
        flat["conditions"][3] = {"kind": "unparsed", "value": "초과학기생"}
        out = rule_metrics.score(prediction(flat), gold())
        self.assertEqual(ratio(out, "structure_match_rate"), (0, 1))
        self.assertEqual(ratio(out, "operator_match_rate"), (1, 2))
        self.assertEqual(ratio(out, "supported_condition_omission_rate"), (0, 3))

    def test_missing_rule_omits_everything(self):
        out = rule_metrics.score(prediction(None), gold())
        self.assertEqual(ratio(out, "supported_condition_omission_rate"), (3, 3))
        self.assertEqual(ratio(out, "structure_match_rate"), (0, 1))
        self.assertFalse(out["per_notice"]["n1"]["rule_returned"])

    def test_notice_without_gold_rule_is_excluded(self):
        g = {"cases": [{"id": "n1", "fields": {}}]}
        out = rule_metrics.score(prediction(RULE), g)
        self.assertEqual(out["notice_count"], 0)


if __name__ == "__main__":
    unittest.main()
