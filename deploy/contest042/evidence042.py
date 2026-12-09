"""Read-only competition projections from CHIRON's integrated 0.4.2.dev0 code."""

from pathlib import Path
from tempfile import TemporaryDirectory

from copilot_v040 import _draft, _open
from catalog042 import GROUPS, NOTICE_IDS, lookup, preparation

from chiron import __version__
from chiron.adaptive_writing import _review_changes
from chiron.collectors.extraction import extract_detail
from chiron.core import Record
from chiron.readiness import assess_readiness, source_revision
from chiron.research_extraction import (
    DOCUMENT_PROPOSAL,
    document_review_task,
    review_document_proposal,
)
from chiron.scholarship_demo import CLOCK, SOURCE

if __version__ != "0.4.2.dev0":
    raise RuntimeError("Unexpected Core version")

CASES = ("missing_letter", "verified_letter", "revised_notice", "missing_attachment")
ROLES = ("quality_engineer", "customer_support")


def _capture(lines):
    url = SOURCE.listing_url + "/required-letter"
    record = Record("required-letter", url, "[합성] 추천서 장학 모집", ("scholarship",), url)
    text = "\n".join([record.title, *lines])
    return extract_detail(record, text, source=SOURCE, content_type="text/plain")


def _letter_notice(day):
    record = _capture(
        [
            "지원 자격: 재학생",
            "필수 조건: 학과장 추천서 필수",
            "신청 요건은 상기 두 개가 전부이며 추가 조건 및 제외 대상과 첨부 파일은 없음.",
            f"신청기간: 2026-12-01 09:00 ~ 2026-12-{day} 18:00",
        ]
    ).record
    return {
        **record.storage(),
        "id": record.key,
        "source_ids": [SOURCE.id],
        "freshness": {"data_origin": "synthetic_example"},
    }


def _partial():
    doc = _capture(["지원 자격", "- 재학생", "제출 서류", "- 학과장 추천서"])
    task = document_review_task(doc, missing_attachments=1)
    (segment,) = task["segments"]
    rule = {"kind": "enrollment", "value": "enrolled"}
    result = review_document_proposal(
        doc,
        {
            "schema": DOCUMENT_PROPOSAL,
            "task_sha256": task["task_sha256"],
            "claims": [{"segment_id": segment["segment_id"], "rule": rule}],
        },
        missing_attachments=1,
    )
    (observation,) = result["observations"]
    if (
        observation["local_rule"] != rule
        or not observation["citations"][0]["locator"].startswith("text line 3,")
        or result["required_rule"] is not None
        or result["requirements_complete"]
        or "MISSING_ATTACHMENT" not in result["blockers"]
    ):
        raise ValueError("Unverified partial result")
    return {
        "origin": "synthetic",
        "case": "missing_attachment",
        "evidence": observation["status"],
        "condition": "enrollment",
        "source_line": 3,
        "document_sha256": result["source_sha256"],
        "missing_attachments": task["missing_attachments"],
        "eligibility": "NEEDS_VERIFICATION",
        "next_step": "CHECK_MISSING_ATTACHMENT",
    }


def readiness(case):
    """Apply the actual Core readiness and document review logic to a fixed fixture."""
    if case == "missing_attachment":
        return _partial()
    if case not in CASES:
        raise ValueError("Unknown scenario")
    original = _letter_notice("20")
    current = _letter_notice("23") if case == "revised_notice" else original
    profile = {"enrollment": "enrolled"}
    first = assess_readiness(original, profile, clock=CLOCK, rejection_policy="off")
    (letter,) = (row for row in first["requirements"] if row["kind"] == "reference")
    tracking = {}
    if case != "missing_letter":
        tracking[letter["id"]] = {
            "opportunity_id": original["id"],
            "source_revision": source_revision(original),
            "requirement_id": letter["id"],
            "state": "evidence_verified",
        }
    result = assess_readiness(current, profile, tracking, clock=CLOCK, rejection_policy="off")
    (reference,) = (row for row in result["requirements"] if row["kind"] == "reference")
    (enrollment,) = (row for row in result["requirements"] if row["kind"] == "enrollment")
    if not reference["trackable"] or not reference["evidence"] or not enrollment["evidence"]:
        raise ValueError("Unbound condition")
    return {
        "origin": "synthetic",
        "case": case,
        "as_of": CLOCK.isoformat(),
        "source_revision": result["source_revision"],
        "proof_revision": source_revision(original) if tracking else None,
        "deadline": result["application_deadline"],
        "enrollment": enrollment["status"],
        "department_head_letter": reference["tracking_state"],
        "eligibility": result["decision"],
        "readiness": result["status"],
        "next_step": {
            "not_started": "GET_DEPARTMENT_HEAD_LETTER",
            "requires_reverification": "RECHECK_CURRENT_NOTICE",
            "evidence_verified": "REVIEW_APPLICATION",
        }[reference["tracking_state"]],
    }


def application(role):
    """Create drafts and check two bounded edits; never accept free-form edits."""
    if role not in ROLES:
        raise ValueError("Unknown synthetic role")
    with TemporaryDirectory(prefix="chiron-042-demo-") as temp:
        app, inventory = _open(Path(temp).resolve(), role)
        state, docs, answers, issues, writing, draft_hash = _draft(app, role, inventory)
        if issues or set(docs) != {"resume", "cover_letter", "experience", "portfolio"}:
            raise ValueError("Unverified draft")
        titles = {item["id"]: item["title"] for item in inventory["experiences"]}
        choices = {a["question_id"]: titles[a["experience_id"]] for a in state["assignments"]}
        edits = []
        number = "12건" if role == "quality_engineer" else "9개"
        for field, old, new in (
            ("action", "하였습니다", "했습니다"),
            ("individual_result", number, "99" + number[-1]),
        ):
            (phrase,) = (
                row
                for row in writing["phrases"]
                if row["question_id"] == "q1"
                and row["kind"] == "cover_letter"
                and row["field"] == field
            )
            if phrase["text"].count(old) != 1:
                raise ValueError("Unexpected writing evidence")
            edits.append({"id": phrase["id"], "text": phrase["text"].replace(old, new)})
        tone, number_edit = _review_changes(
            writing, writing["proposal_template"] | {"edits": edits}
        )
        if tone["disposition"] != "verified" or number_edit["reason"] != "numeric_literal_changed":
            raise ValueError("Unexpected writing verification")
        return {
            "origin": "synthetic",
            "role": role,
            "draft_sha256": draft_hash,
            "draft_kinds": sorted(docs),
            "questions": [
                {"question": q, "experience": choices[q], "answer": answers[q]}
                for q in ("q1", "q2")
            ],
            "tone_edit": tone["disposition"],
            "numeric_edit": number_edit["disposition"],
            "applied": False,
            "download_available": False,
        }


OPERATIONS = {
    "find_official_notices": (
        "group",
        tuple(GROUPS),
        lookup,
        "공식 저장 공고를 분야별로 찾아 신청 마감과 출처, 확인 범위를 보여 줍니다.",
    ),
    "prepare_official_application": (
        "notice_id",
        NOTICE_IDS,
        preparation,
        "선택한 공식 공고의 확인된 신청 기준과 준비 절차를 원문 근거와 함께 정리합니다.",
    ),
    "check_synthetic_readiness": (
        "case",
        CASES,
        readiness,
        "합성 장학 공고의 추천서 준비 상태, 판본 변경과 첨부 누락의 영향을 확인합니다.",
    ),
    "prepare_synthetic_application": (
        "role",
        ROLES,
        application,
        "한 합성 포트폴리오로 두 직무 중 하나의 서류 초안 네 종류와 문항별 답변을 만들고 문체와 수치 변경을 검토합니다.",
    ),
}
