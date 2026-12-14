"""Closed JSON schemas and egress validation for the frozen contest fixtures."""

from datetime import date, datetime
from itertools import product

from contest_intelligence import AVAILABILITY, DECISIONS, RANK_COMPONENTS, SYNTHETIC_SCENARIOS
from contest_output import CATALOG, DATE_FIELDS, FIELD_STATUS, SOURCE_NAMES, SOURCE_STATUS
from jsonschema import Draft202012Validator, FormatChecker
from official_seed import DEADLINE_AT, OFFICIAL_FACTS, STARTS_AT
from official_seed import SOURCE_ID as KOSAF_ID
from v040_seed import SNAPSHOT_FACTS, SNAPSHOT_SOURCE_IDS, SNAPSHOT_SOURCE_NAMES

from chiron.core import canonical_url, digest
from chiron.scholarship_demo import SOURCE as DEMO_SOURCE


def enum(values):
    return {"type": "string", "enum": sorted(set(values))}


def literal(value):
    return {"const": value}


def bounded(maximum, minimum=0):
    return {"type": "integer", "minimum": minimum, "maximum": maximum}


def array(items, maximum, minimum=0, *, unique=False):
    return {
        "type": "array",
        "items": items,
        "maxItems": maximum,
        "minItems": minimum,
        "uniqueItems": unique,
    }


def closed(fields, *, optional=()):
    return {
        "type": "object",
        "properties": fields,
        "required": [name for name in fields if name not in optional],
        "additionalProperties": False,
    }


def choices(*options):
    return {"anyOf": list(options)}


def reference(name):
    return {"$ref": f"#/$defs/{name}"}


def nullable(schema):
    return choices(schema, {"type": "null"})


def token(pattern, maximum, minimum):
    # The final lookahead makes the end check exact even before a final newline.
    return {
        "type": "string",
        "pattern": "^(?:" + pattern + r")$(?![\s\S])",
        "maxLength": maximum,
        "minLength": minimum,
    }


ALL_NOTICES = CATALOG | SNAPSHOT_FACTS
ALL_SOURCES = SOURCE_NAMES | SNAPSHOT_SOURCE_NAMES
SYNTHETIC_URLS = [url for url, row in CATALOG.items() if row["data_origin"] == "synthetic_example"]
NOTICE_SOURCES = {
    digest(canonical_url(url))[:32]: source_id
    for url, source_id in {
        **dict.fromkeys(SYNTHETIC_URLS, DEMO_SOURCE.id),
        **dict.fromkeys(OFFICIAL_FACTS, KOSAF_ID),
        **SNAPSHOT_SOURCE_IDS,
    }.items()
}
URL = enum(ALL_NOTICES)
SYNTHETIC_URL = enum(SYNTHETIC_URLS)
NOTICE_ID = enum(digest(canonical_url(url))[:32] for url in ALL_NOTICES)
SYNTHETIC_NOTICE_ID = enum(digest(canonical_url(url))[:32] for url in SYNTHETIC_URLS)
SOURCE_ID = enum(ALL_SOURCES)
PROFILE_ID = enum(SYNTHETIC_SCENARIOS)
DATE_ONLY = {**token(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", 10, 10), "format": "date"}
DATETIME = {
    **token(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?(?:Z|[+-][0-9]{2}:[0-9]{2})",
        32,
        20,
    ),
    "format": "date-time",
}
DATE_OR_DATETIME = choices(DATE_ONLY, DATETIME)
SHA = token(r"[a-f0-9]{64}", 64, 64)
BOOL = {"type": "boolean"}
COUNT = bounded(1_000_000)
MONEY = bounded(1_000_000_000)
DECISION = enum(DECISIONS)
SOURCE_STATUS_SCHEMA = nullable(enum(SOURCE_STATUS))
SOURCE = closed(
    {
        "id": SOURCE_ID,
        "name": enum(row[0] for row in ALL_SOURCES.values()),
        "listing_url": enum(row[1] for row in ALL_SOURCES.values()),
        "status": SOURCE_STATUS_SCHEMA,
        "observed_at": nullable(DATE_OR_DATETIME),
        "items_stored": nullable(COUNT),
    }
)
COVERAGE = closed(
    {
        "mode": literal("saved_snapshot"),
        "checked_live_for_this_request": literal(False),
        "stored_unique_opportunities": nullable(COUNT),
        "sources": array(SOURCE, len(ALL_SOURCES)),
    }
)


def evidence(value=None):
    parts = {
        "status": enum(FIELD_STATUS),
        "url": nullable(reference("notice_url")),
        "observed_at": nullable(reference("notice_date")),
        "content_sha256": nullable(SHA),
    }
    if value is not None:
        parts["value"] = nullable(value)
    return closed(parts)


EVIDENCE_FIELDS = {
    **dict.fromkeys(DATE_FIELDS, reference("date_evidence")),
    "eligibility": evidence(),
    "hourly_wage": evidence(literal("12,000원")),
    "work_hours": evidence(literal("주 최대 12시간")),
}
SNAPSHOT_RULES = {
    name: enum(row["verification"][name] for row in SNAPSHOT_FACTS.values())
    for name in ("eligibility_status", "window_at_observation", "attachment_status")
}
NOTICE = closed(
    {
        "id": NOTICE_ID,
        "official_url": reference("notice_url"),
        "title": enum(row["title"] for row in ALL_NOTICES.values()),
        "category": enum(row["category"] for row in ALL_NOTICES.values()),
        "data_origin": enum(("synthetic_example", "publisher_snapshot")),
        "checked_live_for_this_request": literal(False),
        "observed_at": nullable(reference("notice_date")),
        "documents_deadline_at": nullable(reference("notice_date")),
        "published_at": nullable(reference("notice_date")),
        "evidence": closed(EVIDENCE_FIELDS, optional=EVIDENCE_FIELDS),
        "snapshot": closed(
            {
                "starts_at": nullable(reference("notice_date")),
                "deadline_at": reference("notice_date"),
                "deadline_precision": enum(("date", "datetime")),
                "scope": literal("PUBLIC_PUBLISHER_SNAPSHOT"),
                "verification": closed(SNAPSHOT_RULES),
            }
        ),
    },
    optional=("snapshot",),
)

NOTICE_DEFS = {
    "notice": NOTICE,
    "notice_url": URL,
    "notice_date": DATE_OR_DATETIME,
    "date_evidence": evidence(reference("notice_date")),
}
NOTICE_OUTPUTS = {
    "search_opportunities",
    "get_opportunity",
    "get_opportunity_evidence",
    "evaluate_eligibility",
    "recommend_opportunities",
}

PREDICATE_FIELDS = {
    "enrollment": {"value": literal("enrolled")},
    "year_in": {"value": array(bounded(9, 1), 9, 1)},
    "gpa": {
        "value": enum(("3.0",)),
        "op": literal("gte"),
        "period": literal("previous_term"),
        "scale": literal("4.5"),
    },
    "credits": {"value": bounded(50), "op": literal("gte"), "period": literal("previous_term")},
    "aid_bracket": {"value": bounded(50), "op": literal("lte"), "term": literal("2027-1")},
    "multichild": {"value": BOOL},
}
PREDICATE = choices(*(closed({"kind": literal(k), **v}) for k, v in PREDICATE_FIELDS.items()))
CHECK = choices(
    *(
        closed(
            {
                "kind": literal(k),
                **v,
                "path": token(r"required(?:\.conditions\[[0-7]\]){0,8}", 120, 8),
                "status": enum(("met", "unmet", "unknown")),
                "under_negation": BOOL,
                "may_resolve_decision": BOOL,
            }
        )
        for k, v in PREDICATE_FIELDS.items()
    )
)

RULE_DEFS = {"predicate": PREDICATE, "rule_8": {"$ref": "#/$defs/predicate"}}
for level in reversed(range(8)):
    child = {"$ref": f"#/$defs/rule_{level + 1}"}
    RULE_DEFS[f"rule_{level}"] = choices(
        {"$ref": "#/$defs/predicate"},
        closed({"operator": enum(("all", "any")), "conditions": array(child, 8, 1)}),
        closed({"operator": literal("not"), "conditions": array(child, 1, 1)}),
    )

DECISION_FIELDS = {
    "decision": DECISION,
    "candidate_status": enum(DECISIONS | {"POTENTIALLY_ELIGIBLE"}),
    "criteria_result": enum(("met", "unmet", "unknown")),
    "criteria_complete": BOOL,
    "condition_tree": nullable({"$ref": "#/$defs/rule_0"}),
    "checks": array(CHECK, 32),
}

NUMBER_RANGE = nullable(
    closed(
        {
            "currency": literal("KRW"),
            "min": nullable(MONEY),
            "max": nullable(MONEY),
            "period": nullable(enum(("hour", "term", "once"))),
        }
    )
)
JOINT_RULE = enum(("unknown", "allowed", "forbidden", "forbid_same_purpose"))
JOINT_RESULT = enum(("incompatible", "needs_verification", "compatible", "not_applicable"))
FUNDING_MEMBER = closed(
    {
        "id": SYNTHETIC_NOTICE_ID,
        "title": enum(ALL_NOTICES[url]["title"] for url in SYNTHETIC_URLS),
        "source_url": SYNTHETIC_URL,
        "kind": enum(("grant", "scholarship", "work")),
        "demo_eligibility": DECISION,
        "application_window": enum(
            ("published_window", "expired", "not_open_yet", "closed", "not_confirmed")
        ),
        "application_deadline_kst": nullable(DATE_OR_DATETIME),
        "joint_application_rule": JOINT_RULE,
        "joint_award_rule": JOINT_RULE,
        "published_award_range": NUMBER_RANGE,
        "one_off_amount_krw": nullable(MONEY),
        "published_payment_date": nullable(DATE_OR_DATETIME),
        "fixed_payment_date": nullable(DATE_ONLY),
        "hourly_wage": NUMBER_RANGE,
        "work_earnings_estimate": nullable(
            closed(
                {
                    "assumed_hours": COUNT,
                    "gross_ceiling_krw_if_all_hours_worked": MONEY,
                    "guaranteed": literal(False),
                    "period": literal("week"),
                }
            )
        ),
    }
)
COMBINATION = closed(
    {
        "ids": array(SYNTHETIC_NOTICE_ID, 4, 2, unique=True),
        "joint_applications": JOINT_RESULT,
        "joint_awards_if_selected": JOINT_RESULT,
        "attendance": enum(("no_overlap_in_published_intervals", "overlap", "needs_verification")),
        "joint_one_off_amount_krw_if_awarded": nullable(MONEY),
    }
)
TASK = enum(("collect_documents", "draft_study_plan", "check_submission"))
FACT_FIELDS = ("task", "action", "individual_result", "role")
FACT_ID = enum("demo-campus-studies@1:" + field for field in FACT_FIELDS)

DOCUMENT_KINDS = ("cover_letter", "experience", "portfolio", "resume")
SCENARIO_EXPERIENCES = {
    "quality_engineer": ("payment_api_release", "incident_reproduction"),
    "customer_support": ("support_triage", "guide_accessibility"),
}
SCENARIO = enum(SCENARIO_EXPERIENCES)
FILE_FORMATS = ("docx", "pdf")
FILE = closed(
    {
        "kind": enum(DOCUMENT_KINDS),
        "format": enum(FILE_FORMATS),
        "sha256": SHA,
        "size_bytes": bounded(8 * 1024 * 1024, 1),
    }
)
UNIQUE_FILE_PAIRS = [
    {
        "contains": {
            "properties": {"kind": literal(kind), "format": literal(fmt)},
            "required": ["kind", "format"],
        },
        "minContains": 0,
        "maxContains": 1,
    }
    for kind, fmt in product(DOCUMENT_KINDS, FILE_FORMATS)
]
FILES = choices(
    closed(
        {
            "status": literal("unavailable"),
            "download_supported": literal(False),
            "records": array(FILE, 0),
        }
    ),
    closed(
        {
            "status": literal("generated_ephemerally"),
            "download_supported": literal(False),
            "records": {**array(FILE, 8, 1), "allOf": UNIQUE_FILE_PAIRS},
        }
    ),
)


def fixed_items(*schemas):
    return {
        "type": "array",
        "prefixItems": list(schemas),
        "items": False,
        "minItems": len(schemas),
        "maxItems": len(schemas),
    }


def demo_result(scenario, experiences):
    questions = [
        closed(
            {
                "id": literal(question_id),
                "experience_id": literal(experience_id),
                "length": closed(
                    {
                        "unit": literal(unit),
                        "current": bounded(maximum),
                        "maximum": literal(maximum),
                    }
                ),
            }
        )
        for question_id, experience_id, unit, maximum in zip(
            ("q1", "q2"), experiences, ("characters", "utf8_bytes"), (500, 1500), strict=True
        )
    ]
    return closed(
        {
            "scenario": literal(scenario),
            "synthetic": literal(True),
            "draft_sha256": SHA,
            "user_review_required": literal(True),
            "document_kinds": literal(list(DOCUMENT_KINDS)),
            "questions": fixed_items(*questions),
            "files": FILES,
        }
    )


OUTPUT_SCHEMAS = {
    "search_opportunities": closed(
        {
            "items": array(reference("notice"), len(ALL_NOTICES)),
            "next_offset": nullable(COUNT),
            "coverage": COVERAGE,
        }
    ),
    "get_opportunity": reference("notice"),
    "get_opportunity_evidence": reference("notice"),
    "get_opportunity_history": closed(
        {
            "id": NOTICE_ID,
            "versions": array(
                closed(
                    {
                        "source_id": SOURCE_ID,
                        "version": COUNT,
                        "observed_at": nullable(DATE_OR_DATETIME),
                    }
                ),
                50,
            ),
        }
    ),
    "get_coverage": COVERAGE,
    "list_sources": closed(
        {"sources": array(SOURCE, len(ALL_SOURCES)), "next_offset": nullable(COUNT)}
    ),
    "get_source_status": closed({"source": SOURCE, "recent_scans": array(SOURCE, 50)}),
    "evaluate_eligibility": {
        **choices(
            closed(
                {
                    "scope": literal("official_snapshot_only"),
                    "notice": reference("notice"),
                    "decision": literal("NEEDS_VERIFICATION"),
                    "reason_code": literal("OFFICIAL_REQUIREMENTS_PARTIAL"),
                }
            ),
            closed(
                {
                    "scope": literal("synthetic_demo"),
                    "profile_id": PROFILE_ID,
                    "notice": reference("notice"),
                    **DECISION_FIELDS,
                }
            ),
        ),
        "$defs": RULE_DEFS,
    },
    "recommend_opportunities": {
        **closed(
            {
                "scope": literal("synthetic_demo"),
                "profile_id": PROFILE_ID,
                "simulation_at": DATETIME,
                "opportunities_considered": bounded(5),
                "eligible": array(SYNTHETIC_NOTICE_ID, 5, unique=True),
                "needs_verification": array(SYNTHETIC_NOTICE_ID, 5, unique=True),
                "items": array(
                    closed(
                        {
                            "notice": reference("notice"),
                            "eligibility": closed(DECISION_FIELDS),
                            "availability": enum(AVAILABILITY),
                            "relevance_score": COUNT,
                            "relevance_components": closed({key: COUNT for key in RANK_COMPONENTS}),
                        }
                    ),
                    5,
                ),
            }
        ),
        "$defs": RULE_DEFS,
    },
    "compare_funding": closed(
        {
            "data_origin": literal("synthetic_example"),
            "profile_id": PROFILE_ID,
            "scenario_clock_kst": DATETIME,
            "members": array(FUNDING_MEMBER, 4, 2),
            "combinations": array(COMBINATION, 11),
            "conditional_living_award_maxima": array(
                closed(
                    {
                        "by_kst_date": DATE_ONLY,
                        "conditional_amount_krw": MONEY,
                        "options": array(array(SYNTHETIC_NOTICE_ID, 4, 1, unique=True), 15, 1),
                    }
                ),
                4,
            ),
            "guaranteed_payout_krw": literal(None),
        }
    ),
    "prepare_application": closed(
        {
            "data_origin": literal("synthetic_example"),
            "opportunity_id": SYNTHETIC_NOTICE_ID,
            "title": literal("[합성] 생활비 지원사업"),
            "source_url": SYNTHETIC_URL,
            "question": closed(
                {"id": literal("study"), "limit": literal(500), "unit": literal("characters")}
            ),
            "question_focus": array(enum(("study_plan", "contribution")), 2, unique=True),
            "experience_facts": array(
                closed(
                    {"id": FACT_ID, "field": enum(FACT_FIELDS), "ownership": literal("individual")}
                ),
                4,
            ),
            "draft_validation": closed(
                {
                    "state": literal("ready_for_review"),
                    "character_count": bounded(500),
                    "evidence_ids": array(FACT_ID, 4, unique=True),
                    "facts_verified": BOOL,
                    "saved": literal(False),
                }
            ),
            "deadline_kst": nullable(DATE_OR_DATETIME),
            "schedule_status": enum(("planned", "insufficient_time", "partial")),
            "schedule": array(
                closed(
                    {
                        "task": TASK,
                        "estimated_minutes": bounded(90, 1),
                        "start_kst": DATETIME,
                        "end_kst": DATETIME,
                    }
                ),
                3,
            ),
            "unscheduled_tasks": array(TASK, 3, unique=True),
        }
    ),
    "prepare_application_demo": choices(
        *(demo_result(s, exp) for s, exp in SCENARIO_EXPERIENCES.items())
    ),
    "review_demo_writing": choices(
        *(
            closed(
                {
                    "scenario": SCENARIO,
                    "synthetic": literal(True),
                    "draft_sha256": SHA,
                    "action": literal(action),
                    "question_id": literal("q1"),
                    "disposition": literal(disposition),
                    "applied": literal(False),
                    "user_review_required": literal(True),
                }
            )
            for action, disposition in (("polish_tone", "verified"), ("alter_number", "rejected"))
        )
    ),
}
# All MCP outputs are objects. Each tool carries only the definitions it uses.
OUTPUT_SCHEMAS = {
    name: {"type": "object", **schema}
    | ({"$defs": NOTICE_DEFS | schema.get("$defs", {})} if name in NOTICE_OUTPUTS else {})
    for name, schema in OUTPUT_SCHEMAS.items()
}
_FORMAT_CHECKER = FormatChecker()


@_FORMAT_CHECKER.checks("date", raises=ValueError)
def _valid_date(value):
    return not isinstance(value, str) or date.fromisoformat(value) is not None


@_FORMAT_CHECKER.checks("date-time", raises=ValueError)
def _valid_datetime(value):
    return not isinstance(value, str) or datetime.fromisoformat(value).utcoffset() is not None


_VALIDATORS = {
    name: Draft202012Validator(schema, format_checker=_FORMAT_CHECKER)
    for name, schema in OUTPUT_SCHEMAS.items()
}


def _verify_publisher_fields(url, fields):
    """Bind present and absent facts to the exact manually reviewed observation."""
    facts = ALL_NOTICES[url]
    dates = {
        name: facts[name] for name in ("starts_at", "deadline_at", "published_at") if name in facts
    }
    if url in OFFICIAL_FACTS:
        dates.update(
            starts_at=STARTS_AT,
            deadline_at=DEADLINE_AT,
            documents_deadline_at=facts["documents_deadline_at"],
        )
    if fields.keys() != dates.keys() | {"eligibility"}:
        raise ValueError("Unexpected official evidence fields")
    observed = datetime.fromisoformat(facts["observed_at"])
    for name, field in fields.items():
        if name == "eligibility":
            status = facts.get("verification", {}).get("eligibility_status", "PARTIAL")
        else:
            if field["value"] != dates[name]:
                raise ValueError("Official date differs from the reviewed snapshot")
            status = "VERIFIED" if dates[name] is not None else "UNVERIFIED"
        # None of these hand-reviewed summaries asserts a full document hash.
        if field["status"] != status or field["content_sha256"] is not None:
            raise ValueError("Unexpected evidence assurance")
        if name != "eligibility" and dates[name] is None:
            if field["url"] is not None or field["observed_at"] is not None:
                raise ValueError("Unobserved date has a provenance claim")
        elif field["url"] != url or datetime.fromisoformat(field["observed_at"]) != observed:
            raise ValueError("Wrong official evidence provenance")


def _notice(notice):
    projected = {**notice}
    url = notice["official_url"]
    known = ALL_NOTICES.get(url)
    if (
        known is None
        or notice.get("id") != digest(canonical_url(url))[:32]
        or any(notice.get(key) != known[key] for key in ("title", "category", "data_origin"))
    ):
        raise ValueError("Notice does not match the public catalog")
    if any(field.get("url") not in (None, url) for field in notice["evidence"].values()):
        raise ValueError("Evidence is not bound to this notice")
    projected["evidence"] = {
        name: {
            key: value
            for key, value in field.items()
            if key != "locator" and (name != "eligibility" or key != "value")
        }
        for name, field in notice["evidence"].items()
    }
    if known["data_origin"] == "publisher_snapshot":
        _verify_publisher_fields(url, projected["evidence"])
    if (url in SNAPSHOT_FACTS) != ("snapshot" in notice):
        raise ValueError("Public snapshot metadata does not match its catalog")
    if "snapshot" in notice:
        snapshot = notice["snapshot"]
        reviewed = SNAPSHOT_FACTS[url]
        if any(
            snapshot.get(field) != reviewed[field]
            for field in ("starts_at", "deadline_at", "verification")
        ):
            raise ValueError("Public snapshot metadata changed")
        if snapshot.get("deadline_precision") != (
            "datetime" if "T" in reviewed["deadline_at"] else "date"
        ):
            raise ValueError("Public snapshot precision does not match the publisher")
        projected["snapshot"] = {**snapshot, "scope": "PUBLIC_PUBLISHER_SNAPSHOT"}
    return projected


def _origin(notice, origin):
    if notice.get("data_origin") != origin:
        raise ValueError("Unexpected notice provenance")
    return _notice(notice)


def _check_synthetic_notice(url, key, title):
    if (
        url not in SYNTHETIC_URLS
        or key != digest(canonical_url(url))[:32]
        or title != ALL_NOTICES[url]["title"]
    ):
        raise ValueError("The synthetic result is not bound to a known notice")


def _matches_request(name, result, args):
    """Schema validity alone cannot bind a response to its intended subject."""
    if name in {"get_opportunity", "get_opportunity_evidence", "get_opportunity_history"}:
        if result["id"] != args["opportunity_id"]:
            return False
        if name == "get_opportunity_history":
            return all(
                row["source_id"] == NOTICE_SOURCES[result["id"]] for row in result["versions"]
            )
    if name == "get_source_status":
        return result["source"]["id"] == args["source_id"]
    if name == "search_opportunities":
        rows = result["items"]
        return len({row["id"] for row in rows}) == len(rows) and all(
            (not args.get("source_id") or NOTICE_SOURCES[row["id"]] == args["source_id"])
            and (not args.get("category") or row["category"] == args["category"])
            for row in rows
        )
    if name == "evaluate_eligibility" and result["notice"]["id"] != args["opportunity_id"]:
        return False
    if name == "prepare_application" and result["opportunity_id"] != args["opportunity_id"]:
        return False
    if name == "compare_funding":
        requested = set(args["opportunity_ids"])
        members = [row["id"] for row in result["members"]]
        if len(members) != len(requested) or set(members) != requested:
            return False
        if any(not set(row["ids"]) <= requested for row in result["combinations"]):
            return False
        if any(
            not set(option) <= requested
            for row in result["conditional_living_award_maxima"]
            for option in row["options"]
        ):
            return False
    if "profile_id" in result and result["profile_id"] != args.get("profile_id", "third_year"):
        return False
    return all(
        result[key] == args[key] for key in ("scenario", "draft_sha256", "action") if key in args
    )


def secure_result(name, result, arguments):
    """Return the projected result only if the exact advertised schema accepts it."""
    validator = _VALIDATORS.get(name) if isinstance(name, str) else None
    if validator is None or not isinstance(result, dict):
        return None
    try:
        if name in {"get_opportunity", "get_opportunity_evidence"}:
            result = _notice(result)
        elif name == "search_opportunities":
            result = {**result, "items": [_notice(row) for row in result["items"]]}
        elif name == "evaluate_eligibility":
            origin = (
                "synthetic_example" if result["scope"] == "synthetic_demo" else "publisher_snapshot"
            )
            result = {**result, "notice": _origin(result["notice"], origin)}
        elif name == "recommend_opportunities":
            result = {
                **result,
                "items": [
                    {**row, "notice": _origin(row["notice"], "synthetic_example")}
                    for row in result["items"]
                ],
            }
        elif name == "compare_funding":
            for member in result["members"]:
                _check_synthetic_notice(member["source_url"], member["id"], member["title"])
        elif name == "prepare_application":
            _check_synthetic_notice(result["source_url"], result["opportunity_id"], result["title"])
        return (
            result
            if validator.is_valid(result) and _matches_request(name, result, arguments)
            else None
        )
    except (AttributeError, KeyError, RecursionError, TypeError, ValueError):
        return None
