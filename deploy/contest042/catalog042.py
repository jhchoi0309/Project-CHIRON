"""Verified public facts and bounded deadline comparison for the contest adapter."""

import json
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import urlsplit

from official_seed import DEADLINE_AT, OFFICIAL_FACTS, SOURCE_ID, STARTS_AT

from chiron.core import digest, json_text

_ROOT = Path(__file__).resolve().parent
_BASE = _ROOT.parent / "be-my-agent" / "v040-notices.json"
_EXTRA = _ROOT / "official-notices-20261209.json"
_BASE_SHA256 = "2c3002f3788a66ea7eb6a4446ed5968000df298e7b9c76315f220ba2c3fc5bd2"
_EXTRA_SHA256 = "9670f040bb66759e68df5a6ad5292ab8a8b5020565b6c03afd5a6bbf6a6f3839"
_MAX_RECORDS = 20
_KST = timedelta(hours=9)
KIND = ("scholarship", "internship", "employment", "competition", "extracurricular")
_GROUP_CATEGORY = {
    "scholarships": "scholarship",
    "internships": "internship",
    "employment": "employment",
    "competitions": "competition",
    "extracurricular": "extracurricular",
}

# Each hint was bound to a fact explicitly mentioned in the dated publisher source.
# The checklist never decides applicant eligibility.
_BASE_REQUIREMENTS = {
    "21507": ("participating_university",),
    "21508": ("enrollment_category",),
    "142523": ("university_recommendation", "academic_criteria"),
    "232656694": (),
    "5843608003": ("full_time_availability",),
    "307583": ("disability_track", "youth_age"),
    "307829": ("full_time_availability",),
}
REQUIREMENT_LABELS = {
    "participating_university": "소속 대학의 사업 참여 여부를 확인하세요.",
    "enrollment_category": "공고의 신청 대상에 본인 학적이 포함되는지 확인하세요.",
    "university_recommendation": "소속 대학의 교내 추천 절차를 확인하세요.",
    "academic_criteria": "공통 성적 기준을 대학 원문에서 확인하세요.",
    "full_time_availability": "공고에 나온 근무일과 전일 근무 가능 여부를 확인하세요.",
    "disability_track": "장애인 제한경쟁 전형의 인정 기준을 확인하세요.",
    "youth_age": "공고가 적용하는 청년 연령과 예외 기준을 확인하세요.",
    "application_form": "공식 신청서와 제출 서류를 확인하세요.",
    "degree_requirement": "학력이나 전공 요건을 기관 원문에서 확인하세요.",
    "smart_grid_topic": "지원할 아이디어가 스마트그리드 연구, 기술 또는 정책 주제에 해당하는지 확인하세요.",
    "smart_city_track": "개인이 지원하는 아이디어 트랙과 기관이 지원하는 기술 서비스 트랙의 양식을 구분하세요.",
    "startup_dorm_enrollment": "입주 시 재적 요건과 2027년 2월 졸업 예정자 제외 기준을 확인하세요.",
    "startup_dorm_age": "대한민국 국적과 만 39세 이하 기준, 창업 관심 또는 기존 창업 요건을 확인하세요.",
    "startup_dorm_documents": "신청서와 사업계획서, 학적증명서, 해당 시 사업자등록증을 준비하세요.",
    "insurance_ambassador_age": "대한민국 국적과 만 19세 이상 기준을 확인하세요.",
    "insurance_ambassador_exclusions": "고교 재학생과 근로복지공단 재직자 제외 기준, 졸업 예정자 예외를 확인하세요.",
    "kins_intern_history": "입원 시점의 청년 연령과 해당 기관의 인턴 이력 제한을 확인하세요.",
    "restricted_recruitment_track": "일반직, 공무직, 기간제 중 지원할 직무의 제한경쟁 기준을 확인하세요.",
    "canon_degree": "4년제 학사 이상 취득 또는 공고가 인정하는 졸업 예정 범위를 확인하세요.",
    "canon_intern_schedule": "2027년 2~3월 인턴십과 2027년 4월 입사가 가능한지 확인하세요.",
    "canon_multiple_applications": "지원할 직무의 요건과 공고 내 중복지원 제한을 확인하세요.",
    "poster_design_documents": "1차 신청의 참가신청서, 동의서, 심사용 이미지와 디자인 원본 파일을 확인하세요.",
}
_ATTACHMENT_STATES = (
    "not_checked", "listed_not_checked", "not_listed", "checked",
)
_ELIGIBILITY_STATES = ("PARTIAL", "UNVERIFIED")
_WINDOW_STATES = (
    "within_published_window", "scheduled", "deadline_announced", "past_published_window",
)


def pinned_json(path, expected):
    raw = path.read_bytes()
    if digest(raw) != expected:
        raise ValueError("Catalog artifact changed")
    return json.loads(raw)


def _local_date(value):
    if not value:
        return None
    if len(value) == 10:
        day = date.fromisoformat(value)
        if day.isoformat() == value:
            return day
    if len(value) == 25:
        instant = datetime.fromisoformat(value)
        if instant.utcoffset() == _KST and instant.isoformat() == value:
            return instant
    raise ValueError("Unsupported local date precision")


def _scope_row(key, row, source_id, publisher, requirements):
    category = {"student_work": "scholarship", "job": "employment"}.get(
        row["category"], row["category"]
    )
    observed = _local_date(row["observed_at"])
    published = _local_date(row.get("published_at"))
    starts = _local_date(row.get("starts_at"))
    deadline = _local_date(row["deadline_at"])
    documents = _local_date(row.get("documents_deadline_at"))
    if not isinstance(observed, datetime) or deadline is None:
        raise ValueError("Missing verified dates")
    url = urlsplit(row["official_url"])
    window = row.get("window_at_observation")
    if window is None:
        observed_day = observed.date()
        deadline_day = deadline.date() if isinstance(deadline, datetime) else deadline
        starts_day = starts.date() if isinstance(starts, datetime) else starts
        if isinstance(deadline, datetime) and observed > deadline or observed_day > deadline_day:
            window = "past_published_window"
        elif isinstance(starts, datetime) and observed < starts or starts_day and observed_day < starts_day:
            window = "scheduled"
        else:
            window = "within_published_window" if starts else "deadline_announced"
    if (
        category not in KIND
        or row["eligibility_status"] not in _ELIGIBILITY_STATES
        or row["attachment_status"] not in _ATTACHMENT_STATES
        or window not in _WINDOW_STATES
        or url.scheme != "https"
        or not url.hostname
        or url.username is not None
        or url.password is not None
        or len(requirements) != len(set(requirements))
        or any(code not in REQUIREMENT_LABELS for code in requirements)
    ):
        raise ValueError("Unrecognized snapshot fields")
    result = {
        "notice_id": key,
        "title": row["title"],
        "category": category,
        "publisher": publisher,
        "source_id": source_id,
        "official_url": row["official_url"],
        "observed_at": observed.isoformat(),
        "published_at": published.isoformat() if published else None,
        "starts_at": starts.isoformat() if starts else None,
        "application_deadline": deadline.isoformat(),
        "deadline_precision": "datetime" if isinstance(deadline, datetime) else "date",
        "documents_and_consent_deadline": documents.isoformat() if documents else None,
        "window_at_observation": window,
        "eligibility_evidence": row["eligibility_status"],
        "attachments": row["attachment_status"],
        "eligibility": "NEEDS_VERIFICATION",
    }
    result["snapshot_revision"] = digest(json_text({"notice": result, "criteria": requirements}))
    return result, requirements


def catalog():
    """Build the public projection from the two pinned data artifacts and the KOSAF seed."""
    base = pinned_json(_BASE, _BASE_SHA256)
    extra = pinned_json(_EXTRA, _EXTRA_SHA256)
    if extra["schema_version"] != 1:
        raise ValueError("Unknown catalog revision")
    rows = {}
    for url, row in OFFICIAL_FACTS.items():
        key = url.rsplit("=", 1)[-1]
        rows[key] = _scope_row(
            key,
            {
                **row,
                "official_url": url,
                "starts_at": STARTS_AT,
                "deadline_at": DEADLINE_AT,
                "eligibility_status": "PARTIAL",
                "attachment_status": "not_checked",
            },
            SOURCE_ID,
            "한국장학재단",
            _BASE_REQUIREMENTS[key],
        )
    for source in base["sources"]:
        for row in source["records"]:
            key = row["key"]
            if key in rows:
                raise ValueError("Duplicate snapshot")
            rows[key] = _scope_row(
                key,
                {**row, **row["verification"], "observed_at": base["observed_at"]},
                source["id"],
                source["name"],
                _BASE_REQUIREMENTS[key],
            )
    if set(rows) != set(_BASE_REQUIREMENTS):
        raise ValueError("Unexpected starting catalog")
    for row in extra["records"]:
        key = row["notice_id"]
        if key in rows:
            raise ValueError("Duplicate snapshot")
        rows[key] = _scope_row(
            key, row, row["source_id"], row["publisher"], tuple(row["requirements"])
        )
    if len(rows) > _MAX_RECORDS or len(rows) != len(
        {row["official_url"] for row, _ in rows.values()}
    ):
        raise ValueError("Unexpected catalog scope")
    return rows


def _group_catalog(rows):
    result = {
        "all": tuple(rows),
        "national_aid": ("21508", "21507"),
        "university_scholarships": ("142523", "232656694"),
    }
    for group, category in _GROUP_CATEGORY.items():
        keys = tuple(key for key, (row, _) in rows.items() if row["category"] == category)
        if keys:
            result[group] = keys
    return result


_REFERENCE_CATALOG = catalog()
GROUPS = _group_catalog(_REFERENCE_CATALOG)
NOTICE_IDS = tuple(_REFERENCE_CATALOG)
MAX_RECORDS = len(NOTICE_IDS)


def _day(value):
    return value[:10]


def lookup(group):
    """Find selected categories without assembling a true/false current status."""
    rows = catalog()
    selected = [rows[key][0] for key in GROUPS[group]]
    # Date-only records are intentionally grouped with their calendar day.
    # On a mixed-precision day no unknown clock time affects sort order.
    selected.sort(key=lambda row: (_day(row["application_deadline"]), row["notice_id"]))
    return {
        "origin": "publisher_snapshot",
        "live": False,
        "total_scope": len(rows),
        "group": group,
        "ordering": "APPLICATION_DATE_KST",
        "items": selected,
    }


def preparation(notice_id):
    """Provide an official-source checklist with a deliberately unissued decision."""
    row, requirements = catalog()[notice_id]
    return {
        "origin": "publisher_snapshot",
        "live": False,
        "notice": row,
        "requirements": [
            {"code": code, "check": REQUIREMENT_LABELS[code], "evidence": "PARTIAL"}
            for code in requirements
        ],
        "next_steps": [
            "CHECK_CURRENT_NOTICE",
            "CHECK_APPLICATION_AND_SUPPORTING_DEADLINES",
            "CHECK_ATTACHMENTS_AND_SELECTION_REQUIREMENTS",
        ],
        "eligibility": "NEEDS_VERIFICATION",
    }


def compare(first, second):
    """Compare two already approved projections, preserving unknown intra-day ordering."""
    rows = []
    for item in (first["notice"], second["notice"]):
        rows.append(
            {
                field: item[field]
                for field in (
                    "notice_id", "title", "category", "publisher", "official_url",
                    "observed_at", "application_deadline", "deadline_precision",
                    "documents_and_consent_deadline", "snapshot_revision",
                )
            }
        )
    a, b = [row["application_deadline"] for row in rows]
    first_day, second_day = _day(a), _day(b)
    if first_day != second_day:
        order = "FIRST_EARLIER" if first_day < second_day else "SECOND_EARLIER"
    elif any(row["deadline_precision"] == "date" for row in rows):
        order = "SAME_DAY_TIME_UNVERIFIED"
    elif a == b:
        order = "SAME_TIMESTAMP"
    else:
        order = "FIRST_EARLIER" if a < b else "SECOND_EARLIER"
    return {"origin": "publisher_snapshot", "live": False, "comparison": order, "items": rows}
