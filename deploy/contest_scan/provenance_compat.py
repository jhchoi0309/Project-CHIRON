"""Reviewed qualifications for facts in the frozen competition catalog."""

from typing import NamedTuple

OBSERVATION_SCOPE = "snapshot_batch"
HUFS_SUPPORT_URL = "https://job.hufs.ac.kr/job/ncEm/job/rcrt/nor/rcrt/view.do?dataSeq=1112325"
DIRECT_DATE_METHOD = "official-contest-snapshot"


class DateQualification(NamedTuple):
    status: str
    method: str
    notes: tuple[tuple[str, str | None], ...]


DATE_QUALIFICATIONS = {
    ("5843608003", "application_deadline"): DateQualification(
        "CROSS_REFERENCED",
        "official-contest-snapshot-cross-referenced-year",
        (("CROSS_REFERENCED_YEAR", HUFS_SUPPORT_URL), ("SCHEDULE_SUBJECT_TO_CHANGE", None)),
    ),
    ("142523", "starts_at"): DateQualification(
        "SOURCE_CONFLICT",
        "official-contest-snapshot-conflicting-weekday",
        (("NUMERIC_DATE_WEEKDAY_CONFLICT", None),),
    ),
}

PUBLISHER_REVISIONS = {
    "142523": {"last_updated_on": "2026-12-07", "checked_on": "2026-12-09"},
}
