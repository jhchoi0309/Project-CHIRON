"""Closed input and output contracts for the read-only competition profile."""

from typing import Annotated, Literal, TypedDict

from provenance_compat import HUFS_SUPPORT_URL, OBSERVATION_SCOPE
from pydantic import AfterValidator, ConfigDict, Field, TypeAdapter
from snapshot import CATEGORIES, NOTICE_IDS

Category = Literal[*CATEGORIES]
CategoryFilter = Literal["all", *CATEGORIES]
NoticeID = Literal[*NOTICE_IDS]


def _distinct(value):
    if len(set(value)) != 2:
        raise ValueError("Two distinct notices are required")
    return value


NoticePair = Annotated[
    list[NoticeID],
    Field(min_length=2, max_length=2, json_schema_extra={"uniqueItems": True}),
    AfterValidator(_distinct),
]


class Closed(TypedDict):
    __pydantic_config__ = ConfigDict(extra="forbid", strict=True)


class Snapshot(Closed):
    source_mode: Literal["saved_snapshot"]
    checked_live_for_this_request: Literal[False]
    observation_scope: Literal[OBSERVATION_SCOPE]


class Publisher(Closed):
    title: str
    publisher: str
    source_id: str
    official_url: str


class EvidenceNote(Closed):
    field: Literal["application_deadline", "starts_at"]
    code: Literal["CROSS_REFERENCED_YEAR", "SCHEDULE_SUBJECT_TO_CHANGE", "NUMERIC_DATE_WEEKDAY_CONFLICT"]
    supporting_url: Literal[HUFS_SUPPORT_URL] | None


class PublisherRevision(Closed):
    last_updated_on: Literal["2026-12-07"]
    checked_on: Literal["2026-12-09"]


class Summary(Snapshot):
    notice_id: NoticeID
    category: Category
    application_deadline: str
    deadline_precision: Literal["date", "datetime"]
    documents_and_consent_deadline: str | None
    observed_at: str
    snapshot_revision: str
    publisher_reference: Publisher
    publisher_revision: PublisherRevision | None
    evidence_notes: Annotated[list[EvidenceNote], Field(max_length=2)]


class Search(Snapshot):
    category: CategoryFilter
    ordering: Literal["APPLICATION_DATE_KST"]
    notice_count: int
    items: list[Summary]


class Notice(Summary):
    published_at: str | None
    starts_at: str | None
    window_at_observation: Literal[
        "within_published_window", "scheduled", "deadline_announced", "past_published_window"
    ]


class DateFact(Closed):
    value: str | None
    status: Literal["RECORDED", "UNVERIFIED", "CROSS_REFERENCED", "SOURCE_CONFLICT"]


class EligibilityFact(Closed):
    status: Literal["PARTIAL", "UNVERIFIED"]


class AttachmentFact(Closed):
    status: Literal["not_checked", "listed_not_checked", "not_listed", "checked"]


class Facts(Closed):
    published_at: DateFact
    starts_at: DateFact
    application_deadline: DateFact
    documents_and_consent_deadline: DateFact
    eligibility: EligibilityFact
    attachments: AttachmentFact


class Requirement(Closed):
    code: str
    label: str
    status: Literal["PARTIAL"]


class Evidence(Snapshot):
    notice: Notice
    field_evidence: Facts
    requirements: list[Requirement]
    eligibility: Literal["NEEDS_VERIFICATION"]


class Comparison(Snapshot):
    items: Annotated[list[Summary], Field(min_length=2, max_length=2)]
    comparison: Literal[
        "FIRST_EARLIER", "SECOND_EARLIER", "SAME_TIMESTAMP", "SAME_DAY_TIME_UNVERIFIED"
    ]


class Counts(Closed):
    scholarship: int
    internship: int
    employment: int
    competition: int
    extracurricular: int


class Source(Closed):
    source_id: str
    publisher: str
    observed_at: str
    notice_count: int


class Coverage(Snapshot):
    notice_count: int
    categories: Counts
    sources: list[Source]


PUBLIC_OUTPUTS = {
    "search_opportunities": TypeAdapter(Search),
    "get_opportunity_evidence": TypeAdapter(Evidence),
    "compare_opportunity_deadlines": TypeAdapter(Comparison),
    "get_coverage": TypeAdapter(Coverage),
}
