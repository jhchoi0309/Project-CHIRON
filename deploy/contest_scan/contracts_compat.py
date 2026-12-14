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
    code: Literal[
        "CROSS_REFERENCED_YEAR", "SCHEDULE_SUBJECT_TO_CHANGE", "NUMERIC_DATE_WEEKDAY_CONFLICT"
    ]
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


READ_ONLY_ANNOTATIONS = {
    "readOnlyHint": True,
    "destructiveHint": False,
    "openWorldHint": False,
}


def _input_contract(**fields):
    schema = {
        "type": "object",
        "properties": {name: TypeAdapter(value).json_schema() for name, value in fields.items()},
        "additionalProperties": False,
    }
    if fields:
        schema["required"] = list(fields)
    return schema


def schema_contract(schema):
    """Remove generated labels only at schema nodes, preserving data field names."""
    if not isinstance(schema, dict):
        raise ValueError("Expected a schema object")
    contract = dict(schema)
    contract.pop("title", None)
    for key in ("$defs", "properties"):
        if key in schema:
            contract[key] = {name: schema_contract(value) for name, value in schema[key].items()}
    if "items" in schema:
        contract["items"] = schema_contract(schema["items"])
    if "anyOf" in schema:
        contract["anyOf"] = [schema_contract(value) for value in schema["anyOf"]]
    return contract


_TOOL_METADATA = {
    "search_opportunities": (
        "분야별로 저장된 공식 공고와 신청 마감을 조회합니다.",
        _input_contract(category=CategoryFilter),
    ),
    "get_opportunity_evidence": (
        "공고별 원문, 관측 시각, 일정, 확인이 필요한 지원 조건을 조회합니다.",
        _input_contract(notice_id=NoticeID),
    ),
    "compare_opportunity_deadlines": (
        "서로 다른 두 공고의 신청 마감을 비교하고 별도 서류 마감도 확인합니다.",
        _input_contract(notice_ids=NoticePair),
    ),
    "get_coverage": (
        "저장된 공고 수, 분야별 건수와 출처별 관측 범위를 조회합니다.",
        _input_contract(),
    ),
}

PUBLIC_TOOL_CONTRACTS = {
    name: {
        "name": name,
        "description": description,
        "inputSchema": schema_contract(inputs),
        "outputSchema": schema_contract(PUBLIC_OUTPUTS[name].json_schema()),
        "annotations": READ_ONLY_ANNOTATIONS,
    }
    for name, (description, inputs) in _TOOL_METADATA.items()
}
