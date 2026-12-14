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
# Public routing identifiers and hosts are reviewed separately from publisher labels.
NOTICE_IDS = (
    "21507",
    "21508",
    "142523",
    "232656694",
    "5843608003",
    "307583",
    "307829",
    "7914",
    "smartcity-ai-2026",
    "21530",
    "duru-186034",
    "307616",
    "mabik-2027-01",
    "22012966",
    "bor-1264",
)
SOURCE_HOSTS = {
    "snapshot:kosaf:20261204": "www.kosaf.go.kr",
    "snapshot:skku:20261205": "www.skku.ac.kr",
    "snapshot:yu:20261205": "www.yu.ac.kr",
    "snapshot:daangn:20261205": "careers.daangn.com",
    "snapshot:alio:20261205": "job.alio.go.kr",
    "snapshot:ksga:20261209": "www.ksga.org",
    "snapshot:smartcity-ai:20261209": "smartcity-ai.kr",
    "snapshot:kosaf:20261209": "www.kosaf.go.kr",
    "snapshot:duru-insurance:20261209": "www.insurancesupport.or.kr",
    "snapshot:alio-kins:20261209": "job.alio.go.kr",
    "snapshot:mabik:20261209": "mabik.re.kr",
    "snapshot:lotte-canon-korea:20261209": "recruit.lotte.co.kr",
    "snapshot:boryeong-festival:20261209": "mudfestival.or.kr",
}
_GROUP_CATEGORY = {
    "scholarships": "scholarship",
    "internships": "internship",
    "employment": "employment",
    "competitions": "competition",
    "extracurricular": "extracurricular",
}
GROUPS = ("all", "national_aid", "university_scholarships", *_GROUP_CATEGORY)
MAX_RECORDS = len(NOTICE_IDS)
APPLICANT_REVIEW = (
    "CHECK_CURRENT_NOTICE",
    "CHECK_APPLICATION_AND_SUPPORTING_DEADLINES",
    "CHECK_ATTACHMENTS_AND_SELECTION_REQUIREMENTS",
)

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
    "participating_university": "소속 대학의 사업 참여 여부",
    "enrollment_category": "신청 대상에 해당하는 학적 구분",
    "university_recommendation": "소속 대학의 교내 추천 절차",
    "academic_criteria": "공통 성적 기준과 대학 원문의 적용 범위",
    "full_time_availability": "공고에 명시된 근무일과 전일 근무 요건",
    "disability_track": "장애인 제한경쟁 전형의 인정 기준",
    "youth_age": "청년 연령과 예외 기준",
    "application_form": "공식 신청서와 제출 서류",
    "degree_requirement": "학력과 전공 요건",
    "smart_grid_topic": "스마트그리드 연구, 기술 또는 정책 분야의 아이디어",
    "smart_city_track": "개인 아이디어 트랙과 기관 기술 서비스 트랙의 제출 양식",
    "startup_dorm_enrollment": "입주 시 재적 요건과 2027년 2월 졸업 예정자 제외 기준",
    "startup_dorm_age": "대한민국 국적, 만 39세 이하, 창업 관심 또는 기존 창업 요건",
    "startup_dorm_documents": "신청서, 사업계획서, 학적증명서, 해당 시 사업자등록증",
    "insurance_ambassador_age": "대한민국 국적과 만 19세 이상 기준",
    "insurance_ambassador_exclusions": "고교 재학생과 근로복지공단 재직자 제외 기준 및 졸업 예정자 예외",
    "kins_intern_history": "공고의 청년 연령 기준과 해당 기관 인턴 이력 제한",
    "restricted_recruitment_track": "일반직, 공무직, 기간제 직무별 제한경쟁 기준",
    "canon_degree": "4년제 학사 이상 취득 또는 인정되는 졸업 예정 범위",
    "canon_intern_schedule": "2027년 2~3월 인턴십과 2027년 4월 입사 일정",
    "canon_multiple_applications": "지원 직무 요건과 공고 내 중복지원 제한",
    "poster_design_documents": "1차 참가신청서, 동의서, 심사용 이미지와 디자인 원본 파일",
}
ATTACHMENT_STATES = (
    "not_checked",
    "listed_not_checked",
    "not_listed",
    "checked",
)
ELIGIBILITY_STATES = ("PARTIAL", "UNVERIFIED")
WINDOW_STATES = (
    "within_published_window",
    "scheduled",
    "deadline_announced",
    "past_published_window",
)
_REFERENCE_FIELDS = ("title", "publisher", "source_id", "official_url")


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


def _label(value):
    return (
        isinstance(value, str)
        and 0 < len(value) <= 160
        and value.isprintable()
        and value.strip() == value
    )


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
        elif (
            isinstance(starts, datetime)
            and observed < starts
            or starts_day
            and observed_day < starts_day
        ):
            window = "scheduled"
        else:
            window = "within_published_window" if starts else "deadline_announced"
    if (
        category not in KIND
        or row["eligibility_status"] not in ELIGIBILITY_STATES
        or row["attachment_status"] not in ATTACHMENT_STATES
        or window not in WINDOW_STATES
        or url.scheme != "https"
        or source_id not in SOURCE_HOSTS
        or url.netloc != SOURCE_HOSTS[source_id]
        or url.fragment
        or len(row["official_url"]) > 500
        or not row["official_url"].isascii()
        or not row["official_url"].isprintable()
        or any(char.isspace() for char in row["official_url"])
        or not _label(row["title"])
        or not _label(publisher)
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
    if (
        set(rows) != set(NOTICE_IDS)
        or len(rows) > _MAX_RECORDS
        or len(rows) != len({row["official_url"] for row, _ in rows.values()})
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


def _day(value):
    return value[:10]


def _public_notice(row):
    """Keep publisher labels and locators together as reference data."""
    return {key: value for key, value in row.items() if key not in _REFERENCE_FIELDS} | {
        "publisher_reference": {key: row[key] for key in _REFERENCE_FIELDS},
    }


def lookup(group):
    """Find selected categories without assembling a true/false current status."""
    rows = catalog()
    selected = [rows[key][0] for key in _group_catalog(rows)[group]]
    # Date-only records are intentionally grouped with their calendar day.
    # On a mixed-precision day no unknown clock time affects sort order.
    selected.sort(key=lambda row: (_day(row["application_deadline"]), row["notice_id"]))
    return {
        "origin": "publisher_snapshot",
        "live": False,
        "total_scope": len(rows),
        "group": group,
        "ordering": "APPLICATION_DATE_KST",
        "items": [_public_notice(row) for row in selected],
    }


def preparation(notice_id):
    """Provide an official-source checklist with a deliberately unissued decision."""
    row, requirements = catalog()[notice_id]
    return {
        "origin": "publisher_snapshot",
        "live": False,
        "notice": _public_notice(row),
        "requirements": [
            {"code": code, "label": REQUIREMENT_LABELS[code], "evidence": "PARTIAL"}
            for code in requirements
        ],
        "applicant_review": list(APPLICANT_REVIEW),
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
                    "notice_id",
                    "category",
                    "publisher_reference",
                    "observed_at",
                    "application_deadline",
                    "deadline_precision",
                    "documents_and_consent_deadline",
                    "snapshot_revision",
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
