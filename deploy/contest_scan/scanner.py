"""Public-only MCP scanner over a fixed, reviewed opportunity snapshot."""

import json
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from jsonschema import Draft202012Validator
from mcp.server.lowlevel import Server
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from mcp.server.transport_security import TransportSecuritySettings
from mcp.types import CallToolResult, TextContent, Tool, ToolAnnotations
from snapshot import CATEGORIES, NOTICE_IDS, PublicSnapshot, _text
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route

from chiron.integrations.remote_guard import TransportGuard, reply
from chiron.integrations.remote_settings import RemoteSettings

VERSION = "0.4.2-scanner.2"
_FAILURE = CallToolResult(
    isError=True,
    content=[TextContent(type="text", text="PUBLIC_RESULT_UNAVAILABLE")],
)


def _object(**fields):
    return {
        "type": "object",
        "properties": fields,
        "required": list(fields),
        "additionalProperties": False,
    }


def _enum(*values):
    return {"type": "string", "enum": list(values)}


def _server(snapshot):
    server = Server("chiron-mcp", VERSION)
    id_schema = _enum(*NOTICE_IDS)
    ops = {
        "search_opportunities": (
            "저장 공고의 분야와 신청 마감 목록.",
            _object(category=_enum("all", *CATEGORIES)),
            snapshot.search,
        ),
        "get_opportunity_evidence": (
            "공고별 출처, 관측일, 일정 및 대상 항목의 확인 상태.",
            _object(notice_id=id_schema),
            snapshot.evidence,
        ),
        "compare_opportunity_deadlines": (
            "두 공고의 신청 마감과 증빙 마감 비교.",
            _object(
                notice_ids={
                    "type": "array",
                    "items": id_schema,
                    "minItems": 2,
                    "maxItems": 2,
                    "uniqueItems": True,
                }
            ),
            snapshot.compare,
        ),
        "get_coverage": (
            "저장 공고와 분야별 건수, 출처별 관측 범위.",
            _object(),
            snapshot.coverage,
        ),
    }
    annotations = ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=False)
    tools = [
        Tool(name=name, description=description, inputSchema=schema, annotations=annotations)
        for name, (description, schema, _) in ops.items()
    ]
    validators = {name: Draft202012Validator(schema) for name, (_, schema, _) in ops.items()}

    @server.list_tools()
    async def list_tools():
        return tools

    # Validate with the declared tool schema and return the same generic response for
    # unsupported requests. Validator details may duplicate caller text.
    @server.call_tool(validate_input=False)
    async def call_tool(name, arguments):
        if name not in ops or not validators[name].is_valid(arguments):
            return _FAILURE
        try:
            result = ops[name][2](**arguments)
        except (KeyError, TypeError, ValueError):
            return _FAILURE
        return CallToolResult(
            structuredContent=result,
            content=[TextContent(type="text", text=_text(result))],
        )

    return server


class ManagedIngress:
    """Expose only the managed public endpoint and health checks."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        method, path = scope["method"], scope["path"]
        if path == "/":
            path = "/healthz" if method == "GET" else "/mcp"
        if path not in ("/mcp", "/healthz", "/readyz"):
            return await reply(send, 404, {"error": "NOT_FOUND"})
        if sum(name == b"host" for name, _ in scope["headers"]) != 1:
            return await reply(send, 400, {"error": "INVALID_HOST"})
        if any(name == b"origin" for name, _ in scope["headers"]):
            return await reply(send, 403, {"error": "ORIGIN_NOT_ALLOWED"})
        if any(name == b"mcp-session-id" for name, _ in scope["headers"]):
            return await reply(send, 400, {"error": "UNAVAILABLE"})
        allowed_headers = {
            b"accept",
            b"content-type",
            b"content-length",
            b"content-encoding",
            b"mcp-protocol-version",
        }
        headers = [(name, value) for name, value in scope["headers"] if name in allowed_headers]
        local = dict(
            scope,
            path=path,
            raw_path=path.encode("ascii"),
            client=("127.0.0.1", 0),
            headers=[*headers, (b"host", b"127.0.0.1:8787")],
        )
        if path != "/mcp" or method != "POST":
            return await self.app(local, receive, send)
        return await self._serve_mcp(local, receive, send)

    async def _serve_mcp(self, scope, receive, send):
        # TransportGuard buffers the complete, size-limited JSON response.
        start = None

        async def publish(event):
            nonlocal start
            if event["type"] == "http.response.start":
                start = event
                return
            body = event.get("body", b"")
            try:
                document = json.loads(body) if body else None
            except (ValueError, RecursionError):
                return await reply(send, 502, {"error": "PUBLIC_RESULT_UNAVAILABLE"})
            if isinstance(document, dict) and "jsonrpc" in document and "error" in document:
                # Stable error text follows the managed build.5 projection policy.
                document["error"] = {"code": -32600, "message": "Request unavailable."}
                body = _text(document).encode()
                headers = [(key, val) for key, val in start["headers"] if key != b"content-length"]
                start = start | {
                    "headers": [*headers, (b"content-length", str(len(body)).encode())]
                }
            await send(start)
            await send(event | {"body": body})

        await self.app(scope, receive, publish)


def create_app(data_dir: Path):
    snapshot = PublicSnapshot(data_dir)
    sdk_logger = logging.getLogger("mcp")
    sdk_logger.handlers[:] = [logging.NullHandler()]
    sdk_logger.propagate = False
    settings = RemoteSettings(max_request_bytes=16384, max_response_bytes=65536)
    manager = StreamableHTTPSessionManager(
        app=_server(snapshot),
        stateless=True,
        json_response=True,
        max_request_body_size=settings.max_request_bytes,
        security_settings=TransportSecuritySettings(
            enable_dns_rebinding_protection=True,
            allowed_hosts=list(settings.hosts),
            allowed_origins=list(settings.origins),
        ),
    )

    @asynccontextmanager
    async def lifespan(_):
        async with manager.run():
            yield

    class Endpoint:
        async def __call__(self, scope, receive, send):
            await manager.handle_request(scope, receive, send)

    async def health(_):
        return JSONResponse({"status": "ready", "version": VERSION})

    app = Starlette(
        routes=[
            Route("/mcp", Endpoint()),
            Route("/healthz", health),
            Route("/readyz", health),
        ],
        lifespan=lifespan,
    )
    app.router.redirect_slashes = False
    return ManagedIngress(TransportGuard(app, settings=settings, authorization=None, metrics=None))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        create_app(Path("/opt/chiron/public-data")),
        host="0.0.0.0",
        port=8000,
        access_log=False,
        proxy_headers=False,
        server_header=False,
        ws="none",
        log_level="warning",
    )
