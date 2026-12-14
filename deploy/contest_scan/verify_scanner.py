"""Verify the scanner's fixed public catalog through the standard MCP client."""

import argparse
import asyncio
import json
from collections import Counter
from itertools import permutations
from pathlib import Path

import httpx
from jsonschema import Draft202012Validator
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

BASE_URL = "http://127.0.0.1:8000"
TOOLS = {
    "search_opportunities",
    "get_opportunity_evidence",
    "compare_opportunity_deadlines",
    "get_coverage",
}
VERSION = "0.4.2-scanner.2"
COUNTS = {
    "scholarship": 4,
    "internship": 4,
    "employment": 2,
    "competition": 3,
    "extracurricular": 2,
}
NOTICE_IDS = {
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
}


def require(condition, description):
    if not condition:
        raise AssertionError(description)


def check_notice(row):
    ref = row["publisher_reference"]
    require(row["notice_id"] in NOTICE_IDS, "Notice ID")
    require(row["category"] in COUNTS, "Category")
    require(row["checked_live_for_this_request"] is False, "Snapshot freshness")
    require(row["deadline_precision"] in {"date", "datetime"}, "Deadline precision")
    require(ref["official_url"].startswith("https://"), "Official reference")
    require(all(ref[field] for field in ("title", "publisher", "source_id")), "Publisher metadata")
    require(bool(row["observed_at"]), "Observation date")


def deadline_order(first, second):
    left, right = first["application_deadline"], second["application_deadline"]
    if left[:10] == right[:10]:
        if "date" in (first["deadline_precision"], second["deadline_precision"]):
            return "SAME_DAY_TIME_UNVERIFIED"
        if left == right:
            return "SAME_TIMESTAMP"
    return "FIRST_EARLIER" if left < right else "SECOND_EARLIER"


async def verify_session(session, *, version=VERSION, fastmcp=False):
    initialized = await session.initialize()
    require(initialized.serverInfo.version == version, "Server identity")
    if fastmcp:
        require(not (await session.list_resources()).resources, "No public resources")
        require(
            not (await session.list_resource_templates()).resourceTemplates, "No resource templates"
        )
        require(not (await session.list_prompts()).prompts, "No public prompts")
    else:
        require(initialized.capabilities.resources is None, "Read-only tools surface")
        require(initialized.capabilities.prompts is None, "Read-only tools surface")
    tools = (await session.list_tools()).tools
    require(len(tools) == len(TOOLS) and {tool.name for tool in tools} == TOOLS, "Tool inventory")
    validators = {}
    for tool in tools:
        hints = tool.annotations
        require(bool(hints) and hints.readOnlyHint is True, "Read-only annotation")
        require(hints.destructiveHint is False and hints.openWorldHint is False, "Tool scope")
        require(tool.inputSchema.get("additionalProperties") is False, "Closed inputs")
        Draft202012Validator.check_schema(tool.inputSchema)
        if tool.outputSchema is not None:
            Draft202012Validator.check_schema(tool.outputSchema)
            validators[tool.name] = Draft202012Validator(tool.outputSchema)

    async def read(tool, arguments):
        result = await session.call_tool(tool, arguments)
        require(not result.isError, f"Successful {tool}")
        document = result.structuredContent
        require(isinstance(document, dict), f"Structured output for {tool}")
        require(len(result.content) == 1, f"Single output for {tool}")
        require(json.loads(result.content[0].text) == document, f"Output parity for {tool}")
        if tool in validators:
            validators[tool].validate(document)
        return document

    search = "search_opportunities"
    evidence_tool = "get_opportunity_evidence"
    compare = "compare_opportunity_deadlines"
    all_rows = (await read(search, {"category": "all"}))["items"]
    ids = {row["notice_id"] for row in all_rows}
    require(len(all_rows) == 15 and ids == NOTICE_IDS, "Fixed catalog membership")
    require(
        Counter(row["category"] for row in all_rows) == COUNTS, "Verified category distribution"
    )
    require(
        len({row["publisher_reference"]["official_url"] for row in all_rows}) == 15,
        "Unique official references",
    )
    by_id = {row["notice_id"]: row for row in all_rows}
    for row in all_rows:
        check_notice(row)

    for category, count in COUNTS.items():
        rows = (await read(search, {"category": category}))["items"]
        require(
            len(rows) == count and all(row["category"] == category for row in rows),
            "Category filtering",
        )
        require(
            all(row == by_id[row["notice_id"]] for row in rows), "Category and catalog consistency"
        )

    for notice_id in sorted(ids):
        evidence = await read(evidence_tool, {"notice_id": notice_id})
        notice = evidence["notice"]
        check_notice(notice)
        require(notice["notice_id"] == notice_id, "Evidence ID binding")
        fields = (
            "notice_id",
            "category",
            "publisher_reference",
            "application_deadline",
            "documents_and_consent_deadline",
            "observed_at",
            "deadline_precision",
        )
        require(
            all(notice[field] == by_id[notice_id][field] for field in fields),
            "Evidence and catalog consistency",
        )
        require(bool(evidence["field_evidence"]), "Evidence availability")
        require(isinstance(evidence["requirements"], list), "Requirements form")
        require(evidence["eligibility"] == "NEEDS_VERIFICATION", "Uncertainty retained")
        require(evidence["checked_live_for_this_request"] is False, "Evidence freshness")

    coverage = await read("get_coverage", {})
    require(coverage["notice_count"] == 15 and len(coverage["categories"]) == 5, "Coverage scope")
    require(len(coverage["sources"]) == 13, "Source coverage")
    require(coverage["checked_live_for_this_request"] is False, "Coverage freshness")

    comparison_examples = (
        ("21507", "21508"),
        ("307829", "bor-1264"),
        ("307616", "22012966"),
        ("22012966", "307616"),
        ("21530", "7914"),
    )
    for first, second in comparison_examples:
        result = await read(compare, {"notice_ids": [first, second]})
        require(
            [row["notice_id"] for row in result["items"]] == [first, second],
            "Comparison ID binding",
        )
        require(
            result["comparison"] == deadline_order(by_id[first], by_id[second]), "Deadline ordering"
        )
    for notice_id in ("21507", "21508"):
        row = by_id[notice_id]
        require(row["application_deadline"] == "2027-01-07T18:00:00+09:00", "Application deadline")
        require(
            row["documents_and_consent_deadline"] == "2027-01-14T18:00:00+09:00",
            "Documents deadline",
        )
    return {
        "version": version,
        "categories": len(COUNTS),
        "official_notices": len(ids),
        "evidence_checks": len(ids),
        "deadline_comparisons": len(comparison_examples),
        "successful_calls": 1 + len(COUNTS) + len(ids) + 1 + len(comparison_examples),
    }


def verify_frozen_snapshot(data_dir):
    from snapshot import PublicSnapshot

    snapshot = PublicSnapshot(data_dir)
    rows = snapshot.search("all")["items"]
    by_id = {row["notice_id"]: row for row in rows}
    require(len(rows) == 15 and set(by_id) == NOTICE_IDS, "Frozen catalog")
    require(Counter(row["category"] for row in rows) == COUNTS, "Frozen categories")
    for row in rows:
        check_notice(row)
    comparisons = list(permutations(sorted(by_id), 2))
    for first, second in comparisons:
        result = snapshot.compare([first, second])
        require(
            result["comparison"] == deadline_order(by_id[first], by_id[second]), "Frozen comparison"
        )
    require(len(comparisons) == 210, "Frozen comparison count")
    return {
        "version": VERSION,
        "tcp": False,
        "official_notices": len(rows),
        "deadline_comparisons": len(comparisons),
    }


async def verify_tcp():
    async with httpx.AsyncClient(trust_env=False, timeout=15) as client:
        for route in ("/healthz", "/readyz"):
            require((await client.get(BASE_URL + route)).status_code == 200, route)
        require(
            (await client.get(BASE_URL + "/mcp/personal")).status_code == 404, "Public surface only"
        )
        async with (
            streamable_http_client(BASE_URL + "/mcp", http_client=client) as (reader, writer, _),
            ClientSession(reader, writer) as session,
        ):
            summary = await verify_session(session)
    print(json.dumps({"tcp": True, **summary}, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tcp", action="store_true")
    if parser.parse_args().tcp:
        asyncio.run(verify_tcp())
    else:
        summary = verify_frozen_snapshot(Path("/opt/chiron/public-data"))
        print(json.dumps(summary, ensure_ascii=False, sort_keys=True))
