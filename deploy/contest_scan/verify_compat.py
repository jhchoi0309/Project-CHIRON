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
from verify_scanner import BASE_URL, TOOLS, require, verify_frozen_snapshot, verify_session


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
            tools = (await session.list_tools()).tools
            require({tool.name for tool in tools} == TOOLS, "Registered public tools only")
            for tool in tools:
                require(
                    tool.model_dump(by_alias=True, exclude_none=True) == PUBLIC_TOOL_CONTRACTS[tool.name],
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
