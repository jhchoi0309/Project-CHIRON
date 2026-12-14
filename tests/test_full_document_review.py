"""Full-document proposals may only narrow decisions through verified quotes."""

import unittest

from chiron.full_document_review import decide, decide_run, sanitize

BODY = "\n".join(
    [
        "2026학년도 장학생 선발 안내",
        "1. 지원 자격",
        "가. 학부 재학생",
        "나. 직전학기 평점 3.5 이상",
        "다. 휴학생 제외",
        "2. 제출 서류",
    ]
)
TITLE = "2026학년도 장학생 선발 안내"
ENROLLED = {"kind": "enrollment", "value": "enrolled", "quote": "학부 재학생"}
LEAVE_PROFILE = {"education_level": "undergraduate", "enrollment": "leave"}
STUDENT_PROFILE = {"education_level": "undergraduate", "enrollment": "enrolled"}


def proposal(*conditions):
    return {"rule": {"operator": "all", "conditions": list(conditions)}}


def run(response, profile, **extra):
    return decide_run(response, body=extra.pop("body", BODY), title=TITLE, profile=profile, **extra)


class FullDocumentReviewTests(unittest.TestCase):
    def test_verified_failing_leaf_proves_ineligible_only_when_runs_agree(self):
        response = proposal(ENROLLED)
        self.assertEqual(run(response, LEAVE_PROFILE)[0], "INELIGIBLE")
        decision, _ = decide([response, response], body=BODY, title=TITLE, profile=LEAVE_PROFILE)
        self.assertEqual(decision, "INELIGIBLE")
        decision, _ = decide([response, None], body=BODY, title=TITLE, profile=LEAVE_PROFILE)
        self.assertEqual(decision, "NEEDS_VERIFICATION")
        decision, _ = decide([response], body=BODY, title=TITLE, profile=LEAVE_PROFILE)
        self.assertEqual(decision, "NEEDS_VERIFICATION")

    def test_quote_must_occur_in_source(self):
        invented = dict(ENROLLED, quote="대학원 재학생")
        self.assertEqual(
            run(proposal(invented), LEAVE_PROFILE), ("NEEDS_VERIFICATION", "QUOTE_NOT_IN_SOURCE")
        )

    def test_numbers_must_occur_in_quote(self):
        gpa = {
            "kind": "gpa",
            "value": "3.8",
            "scale": "4.5",
            "period": "previous_term",
            "quote": "직전학기 평점 3.5 이상",
        }
        profile = dict(
            STUDENT_PROFILE,
            financial_context={"gpa": {"previous_term": {"value": "3.6", "scale": "4.5"}}},
        )
        decision, reason = run(proposal(gpa), profile)
        self.assertEqual(decision, "NEEDS_VERIFICATION")
        self.assertIn(reason, {"NUMBER_NOT_IN_QUOTE", "UNKNOWN"})

    def test_exception_marker_on_continuation_line_holds(self):
        body = BODY.replace("가. 학부 재학생", "가. 학부 재학생\n※ 다만 휴학 예정자도 신청 가능")
        self.assertEqual(
            run(proposal(ENROLLED), LEAVE_PROFILE, body=body)[1], "EXCEPTION_MARKER:enrollment"
        )

    def test_marker_on_next_item_does_not_hold(self):
        body = BODY.replace("다. 휴학생 제외", "다. 단, 장애학생은 성적 미적용")
        self.assertEqual(run(proposal(ENROLLED), LEAVE_PROFILE, body=body)[0], "INELIGIBLE")

    def test_unsupported_leaf_becomes_unknown_not_failure(self):
        bad = {"kind": "enrollment", "value": "enrolled", "term": "2026-2", "quote": "학부 재학생"}
        self.assertEqual(sanitize(bad)["kind"], "unparsed")
        self.assertEqual(run(proposal(bad), LEAVE_PROFILE)[0], "NEEDS_VERIFICATION")

    def test_eligible_is_withheld_by_default(self):
        self.assertEqual(
            run(proposal(ENROLLED), STUDENT_PROFILE),
            ("NEEDS_VERIFICATION", "MET_ELIGIBLE_WITHHELD"),
        )
        self.assertEqual(
            run(proposal(ENROLLED), STUDENT_PROFILE, allow_eligible=True)[0], "ELIGIBLE"
        )

    def test_institution_near_match_holds(self):
        leaf = {
            "kind": "institution_name",
            "value": "인천대학교",
            "quote": "대학 게시판: 인천대학교",
        }
        profile = dict(STUDENT_PROFILE, institution="국립인천대학교")
        decision, reason = decide_run(
            proposal(leaf),
            body=BODY,
            title=TITLE,
            posted_on="대학 게시판: 인천대학교",
            profile=profile,
        )
        self.assertEqual((decision, reason), ("NEEDS_VERIFICATION", "INSTITUTION_NEAR_MATCH"))

    def test_termless_school_year_never_proves_ineligible(self):
        body = BODY.replace("가. 학부 재학생", "가. 2학년 1학기 재학생")
        leaf = {"kind": "year_in", "value": [2], "quote": "2학년 1학기 재학생"}
        profile = dict(STUDENT_PROFILE, year=3)
        self.assertEqual(
            run(proposal(leaf), profile, body=body), ("NEEDS_VERIFICATION", "TERM_UNBOUND:year_in")
        )

    def test_only_self_confirmation_items_left_gives_conditional(self):
        item = {
            "kind": "unparsed",
            "value": "[본인확인] 봉사활동 30시간 이수",
            "quote": "학부 재학생",
        }
        response = proposal(ENROLLED, item)
        decision, runs = decide(
            [response, response],
            body=BODY,
            title=TITLE,
            profile=STUDENT_PROFILE,
            allow_conditional=True,
        )
        self.assertEqual(decision, "CONDITIONAL")
        self.assertIn("봉사활동 30시간 이수", runs[0][1])
        decision, _ = decide([response, response], body=BODY, title=TITLE, profile=STUDENT_PROFILE)
        self.assertEqual(decision, "NEEDS_VERIFICATION")

    def test_excluded_self_item_is_assumed_absent(self):
        item = {"kind": "unparsed", "value": "[본인확인] 징계 이력", "quote": "휴학생 제외"}
        response = proposal(ENROLLED, {"operator": "not", "conditions": [item]})
        self.assertEqual(run(response, STUDENT_PROFILE, allow_conditional=True)[0], "CONDITIONAL")

    def test_qualitative_or_unknown_items_never_become_conditional(self):
        item = {"kind": "unparsed", "value": "[정성] 리더십 우수자", "quote": "학부 재학생"}
        self.assertEqual(
            run(proposal(ENROLLED, item), STUDENT_PROFILE, allow_conditional=True)[0],
            "NEEDS_VERIFICATION",
        )

    def test_unmet_profile_condition_is_not_rescued_by_confirmation(self):
        item = {"kind": "unparsed", "value": "[본인확인] 봉사활동", "quote": "학부 재학생"}
        self.assertEqual(
            run(proposal(ENROLLED, item), LEAVE_PROFILE, allow_conditional=True)[0], "INELIGIBLE"
        )


if __name__ == "__main__":
    unittest.main()
