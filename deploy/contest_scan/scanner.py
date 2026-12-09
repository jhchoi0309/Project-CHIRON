"""Public-only MCP scanner over a fixed, reviewed opportunity snapshot."""

import hashlib
import json
import logging
import sqlite3
from contextlib import asynccontextmanager, closing
from itertools import permutations
from pathlib import Path

from jsonschema import Draft202012Validator
from mcp.server.lowlevel import Server
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from mcp.server.transport_security import TransportSecuritySettings
from mcp.types import CallToolResult, TextContent, Tool, ToolAnnotations
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route

from chiron.integrations.remote_guard import TransportGuard, reply
from chiron.integrations.remote_settings import RemoteSettings

VERSION = "0.4.2-scanner.2"
CATEGORIES = ("scholarship", "internship", "employment", "competition", "extracurricular")
NOTICE_IDS = (
    "21507", "21508", "142523", "232656694", "5843608003", "307583", "307829",
    "7914", "smartcity-ai-2026", "21530", "duru-186034", "307616", "mabik-2027-01",
    "22012966", "bor-1264",
)
APPROVED_CATALOG_SHA256 = "473a0157f1ac69fb3238d85aca6b9c287b714ff5593794172b04193d35e4acd5"
_SNAPSHOT = {
    "source_mode": "saved_snapshot",
    "checked_live_for_this_request": False,
}
_COMPARISONS = {
    "FIRST_EARLIER", "SECOND_EARLIER", "SAME_TIMESTAMP", "SAME_DAY_TIME_UNVERIFIED",
}
_REFERENCE_KEYS = ("title", "publisher", "source_id", "official_url")
_FAILURE = CallToolResult(
    isError=True, content=[TextContent(type="text", text="PUBLIC_RESULT_UNAVAILABLE")],
)
_SUMMARY_KEYS = (
    "notice_id", "category", "application_deadline", "deadline_precision",
    "documents_and_consent_deadline", "observed_at", "snapshot_revision",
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


def _text(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _summary(record):
    return _SNAPSHOT | {field: record[field] for field in _SUMMARY_KEYS} | {
        "publisher_reference": {field: record[field] for field in _REFERENCE_KEYS},
    }


def _date_evidence(record, fields):
    return {
        field: {
            "value": record[field],
            "status": "RECORDED" if record[field] is not None else "UNVERIFIED",
        }
        for field in fields
    }


class PublicSnapshot:
    def __init__(self, data_dir: Path):
        uri = (data_dir / "public.sqlite3").resolve().as_uri() + "?mode=ro&immutable=1"
        with closing(sqlite3.connect(uri, uri=True)) as db:
            db.execute("PRAGMA query_only=ON")
            notices = db.execute("SELECT id, projection FROM notices ORDER BY id").fetchall()
            comparisons = db.execute(
                "SELECT first_id, second_id, result FROM comparisons ORDER BY first_id, second_id"
            ).fetchall()
        observed_digest = hashlib.sha256(_text([notices, comparisons]).encode()).hexdigest()
        if observed_digest != APPROVED_CATALOG_SHA256:
            raise ValueError("Public snapshot does not match the reviewed release")
        self.records = {key: json.loads(row) for key, row in notices}
        self.comparison = {(first, second): result for first, second, result in comparisons}
        if (
            set(self.records) != set(NOTICE_IDS)
            or {record["category"] for record in self.records.values()} != set(CATEGORIES)
            or set(self.comparison) != set(permutations(NOTICE_IDS, 2))
            or not set(self.comparison.values()) <= _COMPARISONS
        ):
            raise ValueError("Public snapshot scope is inconsistent")

    def search(self, category):
        matching = [
            record for record in self.records.values()
            if category == "all" or record["category"] == category
        ]
        matching.sort(key=lambda row: (row["application_deadline"][:10], row["notice_id"]))
        return _SNAPSHOT | {
            "category": category,
            "ordering": "APPLICATION_DATE_KST",
            "notice_count": len(matching),
            "items": [_summary(record) for record in matching],
        }

    def evidence(self, notice_id):
        record = self.records[notice_id]
        notice = _summary(record) | {
            field: record[field]
            for field in ("published_at", "starts_at", "window_at_observation")
        }
        fields = _date_evidence(
            record, ("published_at", "starts_at", "application_deadline", "documents_and_consent_deadline")
        )
        return _SNAPSHOT | {
            "notice": notice,
            "field_evidence": fields | {
                "eligibility": {"status": record["eligibility_evidence"]},
                "attachments": {"status": record["attachments"]},
            },
            "requirements": [item | {"status": "PARTIAL"} for item in record["requirements"]],
            "eligibility": "NEEDS_VERIFICATION",
        }

    def compare(self, notice_ids):
        return _SNAPSHOT | {
            "items": [_summary(self.records[key]) for key in notice_ids],
            "comparison": self.comparison[tuple(notice_ids)],
        }

    def coverage(self):
        categories = dict.fromkeys(CATEGORIES, 0)
        sources = {}
        for record in self.records.values():
            categories[record["category"]] += 1
            source_id = record["source_id"]
            source = sources.setdefault(source_id, {
                "source_id": source_id,
                "publisher": record["publisher"],
                "observed_at": record["observed_at"],
                "notice_count": 0,
            })
            source["observed_at"] = max(source["observed_at"], record["observed_at"])
            source["notice_count"] += 1
        return _SNAPSHOT | {
            "notice_count": len(self.records),
            "categories": categories,
            "sources": sorted(sources.values(), key=lambda item: item["source_id"]),
        }


def _server(snapshot):
    server = Server("chiron-mcp", VERSION)
    id_schema = _enum(*NOTICE_IDS)
    ops = {
        "search_opportunities": (
            "저장 공고의 분야와 신청 마감 목록.",
            _object(category=_enum("all", *CATEGORIES)), snapshot.search,
        ),
        "get_opportunity_evidence": (
            "공고별 출처, 관측일, 일정 및 대상 항목의 확인 상태.",
            _object(notice_id=id_schema), snapshot.evidence,
        ),
        "compare_opportunity_deadlines": (
            "두 공고의 신청 마감과 증빙 마감 비교.",
            _object(notice_ids={
                "type": "array", "items": id_schema, "minItems": 2, "maxItems": 2, "uniqueItems": True,
            }), snapshot.compare,
        ),
        "get_coverage": (
            "저장 공고와 분야별 건수, 출처별 관측 범위.",
            _object(), snapshot.coverage,
        ),
    }
    annotations = ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=False)
    tools = [
        Tool(name=name, description=description, inputSchema=schema, annotations=annotations)
        for name, (description, schema, _) in ops.items()
    ]
    validators = {
        name: Draft202012Validator(schema) for name, (_, schema, _) in ops.items()
    }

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
            b"accept", b"content-type", b"content-length", b"content-encoding", b"mcp-protocol-version",
        }
        headers = [(name, value) for name, value in scope["headers"] if name in allowed_headers]
        local = dict(
            scope, path=path, raw_path=path.encode("ascii"),
            client=("127.0.0.1", 0), headers=[*headers, (b"host", b"127.0.0.1:8787")],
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
                start = start | {"headers": [*headers, (b"content-length", str(len(body)).encode())]}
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
        create_app(Path("/opt/chiron/public-data")), host="0.0.0.0", port=8000,
        access_log=False, proxy_headers=False, server_header=False, ws="none", log_level="warning",
    )
