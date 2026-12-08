"""Read-only competition projections from CHIRON's integrated 0.4.2.dev0 code."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from copilot_v040 import _draft, _open
from official_seed import DEADLINE_AT, OFFICIAL_FACTS, STARTS_AT

from chiron import __version__
from chiron.adaptive_writing import _review_changes
from chiron.collectors.extraction import extract_detail
from chiron.core import Record, digest
from chiron.readiness import assess_readiness, source_revision
from chiron.research_extraction import (
    DOCUMENT_PROPOSAL,
    document_review_task,
    review_document_proposal,
)
from chiron.scholarship_demo import CLOCK, SOURCE

if __version__ != "0.4.2.dev0":
    raise RuntimeError("Unexpected Core version")

CATALOG_PATH = Path(__file__).resolve().parent.parent / "be-my-agent" / "v040-notices.json"
CATALOG_SHA256 = "2c3002f3788a66ea7eb6a4446ed5968000df298e7b9c76315f220ba2c3fc5bd2"
GROUPS = {
    "national_aid": ("21508", "21507"),
    "university_scholarships": ("142523", "232656694"),
    "internships": ("5843608003", "307583"),
    "employment": ("307829",),
}
CASES = ("missing_letter", "verified_letter", "revised_notice", "missing_attachment")
ROLES = ("quality_engineer", "customer_support")


def lookup(group):
    """Return dated publisher facts without any external document prose."""
    raw = CATALOG_PATH.read_bytes()
    if digest(raw) != CATALOG_SHA256:
        raise ValueError("Catalog revision changed")
    catalog = json.loads(raw)
    rows = {
        url.rsplit("=", 1)[-1]: {
            **row,
            "official_url": url,
            "starts_at": STARTS_AT,
            "deadline_at": DEADLINE_AT,
            "eligibility_status": "PARTIAL",
            "attachment_status": "not_checked",
        }
        for url, row in OFFICIAL_FACTS.items()
    }
    for source in catalog["sources"]:
        for row in source["records"]:
            rows[row["key"]] = {
                **row,
                **row["verification"],
                "observed_at": catalog["observed_at"],
            }
    if set(rows) != {key for group_keys in GROUPS.values() for key in group_keys}:
        raise ValueError("Unexpected official snapshot")
    items = []
    for key in GROUPS[group]:
        row = rows[key]
        items.append(
            {
                "notice_id": key,
                "title": row["title"],
                "official_url": row["official_url"],
                "observed_at": row["observed_at"],
                "starts_at": row["starts_at"],
                "application_deadline": row["deadline_at"],
                "deadline_precision": "datetime" if "T" in row["deadline_at"] else "date",
                "documents_and_consent_deadline": row.get("documents_deadline_at"),
                "eligibility_evidence": row["eligibility_status"],
                "attachments": row["attachment_status"],
                "eligibility": "NEEDS_VERIFICATION",
            }
        )
    return {"origin": "publisher_snapshot", "live": False, "total_scope": 7, "items": items}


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
        "저장한 한국장학재단, 대학 장학, 인턴, 채용 공고의 날짜와 확인 범위를 구분합니다.",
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
