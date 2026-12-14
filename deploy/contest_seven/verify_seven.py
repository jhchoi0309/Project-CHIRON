"""Verify approved public compatibility and the expanded catalog with MCP SDK."""

import argparse
import asyncio
import json
from collections import Counter
from contextlib import AsyncExitStack
from hashlib import sha256
from pathlib import Path

import httpx
from catalog042 import catalog
from catalog_seven import PUBLIC_DATA
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from official_seed import SOURCE_ID
from seven import MANIFEST, create_app, manifest_sha256

from chiron import __version__
from chiron.core import canonical_url, digest
from chiron.scholarship_demo import SOURCE

BASE = "http://127.0.0.1:8000"
LEGACY_CASES = "6a20b4e37eff857d5314ee1cf1d218b18ad3873bcdf629e33b50515d5119cdfb"
FILTERS = {
    "scholarship": 3,
    "student_work": 1,
    "internship": 4,
    "employment": 2,
    "competition": 3,
    "extracurricular": 2,
}
READS = ("get_opportunity", "get_opportunity_evidence", "get_opportunity_history")
ITEM_FIELDS = {
    "category",
    "checked_live_for_this_request",
    "data_origin",
    "documents_deadline_at",
    "evidence",
    "id",
    "observed_at",
    "official_url",
    "published_at",
    "title",
}
DAANGN_NOTICE = "https://careers.daangn.com/jobs/role/5843608003/"
DAANGN_SUPPORT = "https://job.hufs.ac.kr/job/ncEm/job/rcrt/nor/rcrt/view.do?dataSeq=1112325"
SKKU_NOTICE = "https://www.skku.ac.kr/skku/campus/skk_comm/notice01.do?articleNo=142523&mode=view"
EVIDENCE_FIELDS = {"status", "value", "url", "observed_at", "locator", "content_sha256"}


def require(condition, location):
    if not condition:
        raise AssertionError(location)


async def check_session(session):
    initialized = await session.initialize()
    require(initialized.serverInfo.version == __version__, "Core version")
    tools = [
        tool.model_dump(mode="json", by_alias=True, exclude_none=True)
        for tool in (await session.list_tools()).tools
    ]
    require(len(tools) == 7 and manifest_sha256(tools) == MANIFEST, "Approved tools/list digest")
    require(not (await session.list_resources()).resources, "No public resources")
    require(
        not (await session.list_resource_templates()).resourceTemplates,
        "No public resource templates",
    )
    require(not (await session.list_prompts()).prompts, "No public prompts")
    successful = rejected = 0

    async def read(name, *, failure=False, **arguments):
        nonlocal successful, rejected
        tool = await session.call_tool(name, arguments)
        require(tool.isError == failure, name)
        require(len(tool.content) == 1 and tool.content[0].type == "text", "One JSON text result")
        body = tool.structuredContent
        require(body == json.loads(tool.content[0].text), "Structured and text parity")
        if failure:
            rejected += 1
            require(body == {"code": "PUBLIC_RESULT_UNAVAILABLE"}, "Approved generic error")
        else:
            successful += 1
        return body

    rows = (await read("search_opportunities"))["items"]
    frozen = {row["official_url"]: row for row, _ in catalog().values()}
    require(
        len(rows) == 15 and {row["official_url"] for row in rows} == frozen.keys(), "Official scope"
    )
    require(Counter(row["category"] for row in rows) == FILTERS, "Public filter coverage")
    for category, count in FILTERS.items():
        result = (await read("search_opportunities", category=category))["items"]
        require(
            len(result) == count and all(row["category"] == category for row in result), category
        )
    funding_rows = (await read("search_opportunities", mode="scholarship"))["items"]
    expected_funding = {
        row["official_url"]
        for row in rows
        if row["category"] in {"scholarship", "student_work"}
        or frozen[row["official_url"]]["notice_id"] == "21530"
    }
    require(
        {row["official_url"] for row in funding_rows} == expected_funding,
        "Scholarship support mode",
    )

    legacy_results = {}
    for label, arguments in (
        ("search_official_kosaf", {"source_id": SOURCE_ID}),
        ("search_fixture", {"source_id": SOURCE.id}),
        ("search_kosaf_page1", {"source_id": SOURCE_ID, "limit": 1}),
        ("search_kosaf_page2", {"source_id": SOURCE_ID, "limit": 1, "offset": 1}),
    ):
        result = await read("search_opportunities", **arguments)
        legacy_results[label] = {key: result[key] for key in ("items", "next_offset")}
    old_official = legacy_results["search_official_kosaf"]["items"]
    old_fixtures = legacy_results["search_fixture"]["items"]
    require(len(old_official) == 2 and len(old_fixtures) == 5, "Unchanged seed partitions")
    require(all(row["data_origin"] == "synthetic_example" for row in old_fixtures), "Fixture label")
    old_ids = {row["id"] for row in (*old_official, *old_fixtures)}

    for row in [*rows, *old_fixtures]:
        key, url = row["id"], row["official_url"]
        require(
            set(row) == ITEM_FIELDS and key == digest(canonical_url(url))[:32],
            "Public record shape",
        )
        for name in READS:
            answer = await read(name, opportunity_id=key)
            if key in old_ids:
                legacy_results[f"{name}/{key}"] = answer
            if name == "get_opportunity_history":
                require(answer["id"] == key and len(answer["versions"]) == 1, "Dated history")
            elif url in frozen or name == "get_opportunity":
                require(answer == row, "Legacy detail/evidence match")
        if url in frozen:
            native = frozen[url]
            deadline = row["evidence"]["deadline_at"]
            deadline_url = DAANGN_SUPPORT if url == DAANGN_NOTICE else url
            require(
                deadline["value"] == native["application_deadline"]
                and deadline["url"] == deadline_url,
                "Deadline with exact reviewed source and precision",
            )
            if url == DAANGN_NOTICE:
                require(
                    set(deadline) == EVIDENCE_FIELDS
                    and deadline["status"] == "PARTIAL"
                    and deadline["locator"] == "모집기간 연도 교차 확인과 예정 마감",
                    "Daangn deadline corroboration",
                )
            if url == SKKU_NOTICE:
                starts = row["evidence"]["starts_at"]
                require(
                    set(starts) == EVIDENCE_FIELDS
                    and starts["status"] == "PARTIAL"
                    and starts["value"] == "2026-12-02T09:00:00+09:00"
                    and starts["url"] == url
                    and starts["locator"] == "신청방법 시작 날짜와 요일 불일치"
                    and deadline["status"] == "VERIFIED",
                    "SKKU start date and weekday conflict",
                )
            require(row["checked_live_for_this_request"] is False, "Snapshot scope")

    coverage = await read("get_coverage")
    require(
        coverage["stored_unique_opportunities"] == 20 and len(coverage["sources"]) == 14,
        "Coverage totals",
    )
    require(len((await read("list_sources"))["sources"]) == 14, "Public sources")
    for source in (SOURCE_ID, SOURCE.id):
        legacy_results[f"status/{source}"] = await read("get_source_status", source_id=source)
    legacy_results["ordinary_missing_id"] = await read(
        "get_opportunity",
        opportunity_id="0" * 32,
        failure=True,
    )
    require(
        len(legacy_results) == 28 and manifest_sha256(legacy_results) == LEGACY_CASES,
        "Frozen build.5 result components",
    )
    await read(
        "get_opportunity_evidence", opportunity_id=rows[0]["id"], action="evidence", failure=True
    )
    await read("get_coverage", extra=True, failure=True)
    return {
        "version": __version__,
        "tools": len(tools),
        "official_notices": len(rows),
        "fixtures": len(old_fixtures),
        "scope_sources": len(coverage["sources"]),
        "legacy_cases": len(legacy_results),
        "legacy_cases_sha256": LEGACY_CASES,
        "manifest_sha256": MANIFEST,
        "successful_calls": successful,
        "error_checks": rejected,
    }


async def verify(data_dir, *, tcp=False):
    database = data_dir / "public.sqlite3"
    fingerprint = sha256(database.read_bytes()).digest()
    async with AsyncExitStack() as stack:
        transport = None
        if not tcp:
            app = create_app(data_dir)
            await stack.enter_async_context(app.public_app.router.lifespan_context(app.public_app))
            transport = httpx.ASGITransport(app=app)
        client = await stack.enter_async_context(
            httpx.AsyncClient(transport=transport, trust_env=False)
        )
        for route in ("/", "/healthz", "/readyz"):
            require((await client.get(BASE + route)).status_code == 200, route)
        require((await client.get(BASE + "/mcp/personal")).status_code == 404, "No personal route")
        async with (
            streamable_http_client(BASE + "/mcp", http_client=client) as (reader, writer, _),
            ClientSession(reader, writer) as session,
        ):
            result = await check_session(session)
    require({entry.name for entry in data_dir.iterdir()} == {database.name}, "Only public data")
    require(sha256(database.read_bytes()).digest() == fingerprint, "Read-only database")
    return {**result, "tcp": tcp, "database_unchanged": True}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=PUBLIC_DATA)
    parser.add_argument("--tcp", action="store_true")
    args = parser.parse_args()
    print(json.dumps(asyncio.run(verify(args.data_dir, tcp=args.tcp)), sort_keys=True))
