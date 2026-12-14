"""Verify the compatibility candidate with the standard MCP HTTP client."""

import argparse
import asyncio
import json
from contextlib import AsyncExitStack
from hashlib import sha256
from pathlib import Path

import httpx
from compat import PUBLIC_DATA, VERSION, create_app
from contracts_compat import PUBLIC_TOOL_CONTRACTS
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from provenance_compat import HUFS_SUPPORT_URL
from verify_scanner import BASE_URL, TOOLS, require, verify_frozen_snapshot, verify_session


async def verify_provenance(session):
    async def read(name, arguments):
        result = await session.call_tool(name, arguments)
        data = result.structuredContent
        require(not result.isError and data["observation_scope"] == "snapshot_batch", name)
        require(json.loads(result.content[0].text) == data, "Provenance output parity")
        return data

    daangn = await read("get_opportunity_evidence", {"notice_id": "5843608003"})
    require(
        daangn["field_evidence"]["application_deadline"]
        == {
            "value": "2026-12-13T23:59:00+09:00",
            "status": "CROSS_REFERENCED",
        },
        "Corroborated deadline",
    )
    require(
        daangn["notice"]["evidence_notes"]
        == [
            {
                "field": "application_deadline",
                "code": "CROSS_REFERENCED_YEAR",
                "supporting_url": HUFS_SUPPORT_URL,
            },
            {
                "field": "application_deadline",
                "code": "SCHEDULE_SUBJECT_TO_CHANGE",
                "supporting_url": None,
            },
        ],
        "Bounded corroboration notes",
    )
    skku = await read("get_opportunity_evidence", {"notice_id": "142523"})
    require(
        skku["notice"]["observed_at"] == "2026-12-05T13:28:03+09:00"
        and skku["notice"]["publisher_revision"]
        == {
            "last_updated_on": "2026-12-07",
            "checked_on": "2026-12-09",
        },
        "Separate publisher revision and observation",
    )
    require(
        skku["notice"]["evidence_notes"]
        == [
            {"field": "starts_at", "code": "NUMERIC_DATE_WEEKDAY_CONFLICT", "supporting_url": None},
        ]
        and skku["field_evidence"]["starts_at"]
        == {
            "value": "2026-12-02T09:00:00+09:00",
            "status": "SOURCE_CONFLICT",
        },
        "Unresolved start weekday",
    )
    comparison = await read(
        "compare_opportunity_deadlines",
        {"notice_ids": ["5843608003", "142523"]},
    )
    require(
        comparison["comparison"] == "FIRST_EARLIER"
        and comparison["items"][0]["evidence_notes"] == daangn["notice"]["evidence_notes"]
        and comparison["items"][1]["evidence_notes"] == [],
        "Deadline order and relevant notes",
    )


async def verify(data_dir, *, tcp):
    database = data_dir / "public.sqlite3"
    fingerprint = sha256(database.read_bytes()).digest()
    frozen = verify_frozen_snapshot(data_dir)
    async with AsyncExitStack() as stack:
        transport = None
        if not tcp:
            app = create_app(data_dir)
            await stack.enter_async_context(app.public_app.router.lifespan_context(app.public_app))
            transport = httpx.ASGITransport(app=app)
        client = await stack.enter_async_context(
            httpx.AsyncClient(transport=transport, trust_env=False, timeout=15),
        )
        for route in ("/", "/healthz", "/readyz"):
            require((await client.get(BASE_URL + route)).status_code == 200, route)
        require(
            (await client.get(BASE_URL + "/mcp/personal")).status_code == 404,
            "No personal route",
        )
        async with (
            streamable_http_client(BASE_URL + "/mcp", http_client=client) as (reader, writer, _),
            ClientSession(reader, writer) as session,
        ):
            summary = await verify_session(session, version=VERSION, fastmcp=True)
            await verify_provenance(session)
            tools = (await session.list_tools()).tools
            require({tool.name for tool in tools} == TOOLS, "Registered public tools only")
            for tool in tools:
                require(tool.outputSchema["additionalProperties"] is False, "Closed output schema")
                require(
                    tool.model_dump(by_alias=True, exclude_none=True)
                    == PUBLIC_TOOL_CONTRACTS[tool.name],
                    "Exact published tool contract",
                )
            error_cases = (
                ("search_opportunities", {"category": "unlisted"}),
                ("compare_opportunity_deadlines", {"notice_ids": ["21507", "21507"]}),
                ("get_coverage", {"extra": True}),
            )
            for tool_name, arguments in error_cases:
                error = await session.call_tool(tool_name, arguments)
                expected = {"code": "PUBLIC_RESULT_UNAVAILABLE"}
                require(error.isError and error.structuredContent == expected, "Closed tool errors")
                require(json.loads(error.content[0].text) == expected, "Error output parity")
    require({entry.name for entry in data_dir.iterdir()} == {database.name}, "Only public data")
    require(sha256(database.read_bytes()).digest() == fingerprint, "Core database unchanged")
    return {
        **summary,
        "tcp": tcp,
        "frozen_deadline_pairs": frozen["deadline_comparisons"],
        "validated_tool_errors": len(error_cases),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=PUBLIC_DATA)
    parser.add_argument("--tcp", action="store_true")
    args = parser.parse_args()
    print(json.dumps(asyncio.run(verify(args.data_dir, tcp=args.tcp)), sort_keys=True))
