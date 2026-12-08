"""Closed input and output boundary for the Builder's pinned CHIRON runtime."""

import json
import re
import unicodedata
from datetime import date
from pathlib import Path

from anyio import CapacityLimiter, fail_after, to_thread
from contest_engines import ENGINE_TOOLS, engine_result
from contest_intelligence import synthetic_profile
from contest_output import CATALOG, SOURCE_NAMES, result_envelope, safe_envelope
from contest_output import safe_result as project_public
from contest_security import OUTPUT_SCHEMAS, secure_result
from copilot_v040 import COPILOT_REVIEW_ACTIONS, prepare_application_demo, review_demo_writing
from jsonschema import Draft202012Validator
from managed import ManagedIngress as BaseIngress
from mcp.shared.version import SUPPORTED_PROTOCOL_VERSIONS
from v040_seed import SNAPSHOT_FACTS, SNAPSHOT_SOURCE_NAMES

from chiron.integrations.remote_guard import reply
from chiron.integrations.remote_mcp import create_app
from chiron.service import Chiron

_PUBLIC_CATALOG = CATALOG | SNAPSHOT_FACTS
_PUBLIC_SOURCES = SOURCE_NAMES | SNAPSHOT_SOURCE_NAMES
_SCENARIO = {"type": "string", "enum": ["quality_engineer", "customer_support"]}
_DIGEST = "[a-f0-9]{64}"
_ID = {"type": "string", "pattern": "^[a-f0-9]{32}$"}
_REQUEST_ID = re.compile(r"(?:[0-9]{1,16}|[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12})")
_ANNOTATIONS = {
    "readOnlyHint": True,
    "destructiveHint": False,
    "idempotentHint": True,
    "openWorldHint": False,
}
_MAX_PARALLEL_PACKETS = CapacityLimiter(2)
_MAX_REQUEST_BYTES = 65_536


def _object(properties, required=()):
    return {
        "type": "object",
        "properties": properties,
        "additionalProperties": False,
        "required": list(required),
    }


def _limit(maximum):
    return {"type": "integer", "minimum": 1, "maximum": maximum}


def _choice(*values):
    return {"type": "string", "enum": list(values)}


_OFFSET = {"type": "integer", "minimum": 0, "maximum": 100_000}
_PUBLIC_INPUTS = {
    "search_opportunities": _object(
        {
            "keyword": {"type": "string", "maxLength": 200},
            "category": _choice("", *sorted({row["category"] for row in _PUBLIC_CATALOG.values()})),
            "source_id": _choice("", *sorted(_PUBLIC_SOURCES)),
            "limit": _limit(100),
            "offset": _OFFSET,
            "mode": _choice("all", "scholarship"),
            "title_match": _choice("literal", "hangul_spacing"),
            "closing_by": {
                "anyOf": [
                    {"type": "string", "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}$"},
                    {"type": "null"},
                ]
            },
        }
    ),
    **{
        name: _object({"opportunity_id": _ID}, ("opportunity_id",))
        for name in ("get_opportunity", "get_opportunity_evidence", "get_opportunity_history")
    },
    "get_coverage": _object({}),
    "list_sources": _object({"limit": _limit(100), "offset": _OFFSET}),
    "get_source_status": _object(
        {"source_id": _choice(*sorted(_PUBLIC_SOURCES)), "limit": _limit(50)}, ("source_id",)
    ),
}


def _input_contract(schema):
    """Keep validation constraints, excluding display text from nested schemas."""
    if isinstance(schema, list):
        return [_input_contract(v) for v in schema]
    if isinstance(schema, dict):
        return {
            k: _input_contract(v)
            for k, v in schema.items()
            if k not in {"title", "description", "examples", "$comment"}
        }
    return schema


def _tool(name, description, properties):
    return {
        "name": name,
        "description": description,
        "inputSchema": _object(properties, properties),
        "annotations": _ANNOTATIONS,
    }


COPILOT_TOOLS = (
    _tool(
        "prepare_application_demo",
        "QA와 고객지원 합성 사례의 문항, 경험 ID 및 문서 검증 결과 조회",
        {"scenario": _SCENARIO},
    ),
    _tool(
        "review_demo_writing",
        "합성 초안의 문체 또는 수치 변경에 대한 검증 결과 조회",
        {
            "scenario": _SCENARIO,
            "draft_sha256": {"type": "string", "pattern": "^" + _DIGEST + "$"},
            "action": _choice(*COPILOT_REVIEW_ACTIONS),
        },
    ),
)
_EXTENDED = {tool["name"]: tool for tool in (*ENGINE_TOOLS, *COPILOT_TOOLS)}
_INPUTS = _PUBLIC_INPUTS | {
    name: _input_contract(tool["inputSchema"]) for name, tool in _EXTENDED.items()
}
_VALIDATORS = {name: Draft202012Validator(schema) for name, schema in _INPUTS.items()}


def _request_id(value):
    return (
        type(value) is int
        and 0 <= value <= 2**53 - 1
        or isinstance(value, str)
        and _REQUEST_ID.fullmatch(value) is not None
    )


def _unique_pairs(items):
    values = dict(items)
    if len(items) != len(values):
        raise ValueError("Duplicate keys")
    return values


def _non_json_number(_):
    raise ValueError("Invalid number")


def _arguments_valid(name, arguments):
    validator = _VALIDATORS.get(name) if isinstance(name, str) else None
    if validator is None or not isinstance(arguments, dict) or not validator.is_valid(arguments):
        return False
    for field, pattern in (("opportunity_id", r"[a-f0-9]{32}"), ("draft_sha256", _DIGEST)):
        if field in arguments and re.fullmatch(pattern, arguments[field]) is None:
            return False
    if name == "search_opportunities":
        query = arguments.get("keyword", "")
        if any(unicodedata.category(char).startswith("C") for char in query):
            return False
        if day := arguments.get("closing_by"):
            try:
                if date.fromisoformat(day).isoformat() != day:
                    return False
            except ValueError:
                return False
    return True


def _rpc_error(request_id, code, message):
    return {
        "jsonrpc": "2.0",
        "id": request_id if _request_id(request_id) else None,
        "error": {"code": code, "message": message},
    }


def _mcp_frame_error(message):
    if (
        not isinstance(message, dict)
        or message.get("jsonrpc") != "2.0"
        or message.keys() - {"jsonrpc", "id", "method", "params"}
    ):
        return _rpc_error(None, -32600, "Request unavailable.")
    method, request_id, params = message.get("method"), message.get("id"), message.get("params", {})
    if method == "notifications/initialized" and "id" not in message and params == {}:
        return None
    if not _request_id(request_id):
        return _rpc_error(None, -32600, "Request unavailable.")
    if method == "tools/call":
        if (
            not isinstance(params, dict)
            or params.keys() - {"name", "arguments"}
            or not _arguments_valid(params.get("name"), params.get("arguments", {}))
        ):
            return result_envelope(message, None)
        return None
    if (
        method in ("tools/list", "ping")
        and params == {}
        or (
            method == "initialize"
            and isinstance(params, dict)
            and (
                params.keys() <= {"protocolVersion", "capabilities", "clientInfo"}
                and params.get("protocolVersion") in SUPPORTED_PROTOCOL_VERSIONS
                and isinstance(params.get("capabilities"), dict)
                and isinstance(params.get("clientInfo"), dict)
            )
        )
    ):
        return None
    return _rpc_error(request_id, -32601, "Method unavailable.")


def safe_result(name, data):
    result = project_public(name, data, catalog=_PUBLIC_CATALOG, source_names=_PUBLIC_SOURCES)
    if result is None:
        return None
    notices = (
        result["items"]
        if name == "search_opportunities"
        else ((result,) if name in ("get_opportunity", "get_opportunity_evidence") else ())
    )
    for row in notices:
        if (known := SNAPSHOT_FACTS.get(row["official_url"])) is not None:
            deadline = known["deadline_at"]
            row["snapshot"] = {
                "starts_at": known["starts_at"],
                "deadline_at": deadline,
                "deadline_precision": "datetime" if "T" in deadline else "date",
                "scope": "PUBLIC_PUBLISHER_SNAPSHOT",
                "verification": known["verification"],
            }
    return result


def _extra_official_eligibility(data_dir, arguments):
    if synthetic_profile(arguments["profile_id"]) is None:
        return None
    item = Chiron(data_dir, public_read_only=True).public.get(arguments["opportunity_id"])
    notice = safe_result("get_opportunity", item)
    if notice is None or notice["official_url"] not in SNAPSHOT_FACTS:
        return None
    return {
        "scope": "official_snapshot_only",
        "notice": notice,
        "decision": "NEEDS_VERIFICATION",
        "reason_code": "OFFICIAL_REQUIREMENTS_PARTIAL",
    }


async def _tool_call(request, response, data_dir):
    args = request["params"].get("arguments", {})
    name = request["params"]["name"]
    if not _arguments_valid(name, args) or response.get("id") != request["id"]:
        return None
    result = response.get("result", {})
    if name not in _EXTENDED:
        data = result.get("structuredContent")
        if result.get("isError") is not False or not isinstance(data, dict):
            return None
        value = safe_result(name, data)
    else:
        # Only the pinned SDK's exact unregistered-tool reply permits a local
        # handler. An unrelated denial or runtime failure must not trigger it.
        expected = [{"type": "text", "text": f"Unknown tool: {name}"}]
        if (
            result.keys() != {"isError", "content"}
            or result["isError"] is not True
            or result["content"] != expected
        ):
            return None
        if name == "prepare_application_demo":
            value = await to_thread.run_sync(
                prepare_application_demo, args["scenario"], limiter=_MAX_PARALLEL_PACKETS
            )
        elif name == "review_demo_writing":
            value = await to_thread.run_sync(
                review_demo_writing,
                args["scenario"],
                args["draft_sha256"],
                args["action"],
                limiter=_MAX_PARALLEL_PACKETS,
            )
        else:
            _, value = await engine_result(request, response, data_dir)
            if name == "evaluate_eligibility" and value is None:
                value = await to_thread.run_sync(_extra_official_eligibility, data_dir, args)
    return secure_result(name, value, args)


async def _project(request, response, data_dir):
    method = request["method"]
    if method == "tools/call":
        try:
            return result_envelope(request, await _tool_call(request, response, data_dir))
        except Exception:
            # No exception from a parser, filesystem or pinned runtime is a public field.
            return result_envelope(request, None)
    if method == "tools/list" and "result" in response:
        listing = safe_envelope(request, response, tuple(_EXTENDED.values()))
        tools = [
            {
                "name": item["name"],
                "description": item["description"],
                "annotations": item["annotations"],
                "inputSchema": _INPUTS[item["name"]],
                "outputSchema": OUTPUT_SCHEMAS[item["name"]],
            }
            for item in listing["result"]["tools"]
            if item["name"] in OUTPUT_SCHEMAS
        ]
        return {"jsonrpc": "2.0", "id": request["id"], "result": {"tools": tools}}
    if method == "initialize" and "result" in response:
        result = response["result"]
        if result.get("protocolVersion") not in SUPPORTED_PROTOCOL_VERSIONS:
            return _rpc_error(request["id"], -32600, "Request unavailable.")
        return {
            "jsonrpc": "2.0",
            "id": request["id"],
            "result": {
                "protocolVersion": result["protocolVersion"],
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": "CHIRON Builder", "version": "0.4.0-build.5"},
            },
        }
    if method == "ping" and "result" in response:
        return {"jsonrpc": "2.0", "id": request["id"], "result": {}}
    return _rpc_error(request.get("id"), -32600, "Request unavailable.")


def _checked_runtime(app, request):
    """Allow only a matching RPC reply or an empty notification acknowledgement."""

    async def checked(scope, receive, send):
        status = None
        body = None

        async def capture(event):
            nonlocal status, body
            if event["type"] == "http.response.start" and status is None:
                status = event["status"]
            elif (
                event["type"] == "http.response.body"
                and status is not None
                and body is None
                and not event.get("more_body")
            ):
                body = event.get("body", b"")
            else:
                raise ValueError("Unexpected response frame")

        # The pinned transport already coalesces and bounds the body. Rebuild
        # headers here so even its error path cannot publish arbitrary metadata.
        await app(scope, receive, capture)
        if isinstance(status, int) and 400 <= status < 600:
            await reply(send, int(status), {"error": "PUBLIC_RESULT_UNAVAILABLE"})
            return
        if request["method"] == "notifications/initialized":
            if status != 202 or body != b"":
                raise ValueError("Invalid notification acknowledgement")
            await send({"type": "http.response.start", "status": 202, "headers": []})
            await send({"type": "http.response.body", "body": b""})
            return
        if status != 200 or not body:
            raise ValueError("Invalid RPC response status")
        frame = json.loads(
            body.decode("utf-8"),
            object_pairs_hook=_unique_pairs,
            parse_constant=_non_json_number,
        )
        if (
            not isinstance(frame, dict)
            or frame.keys() not in ({"jsonrpc", "id", "result"}, {"jsonrpc", "id", "error"})
            or frame["jsonrpc"] != "2.0"
            or not _request_id(frame["id"])
            or frame["id"] != request["id"]
            or not isinstance(frame.get("result", frame.get("error")), dict)
        ):
            raise ValueError("Invalid RPC response envelope")
        # The shared ingress now applies the tool-specific projection.
        await reply(send, 200, frame)

    return checked


class ManagedIngress(BaseIngress):
    def __init__(self, public_app, data_dir):
        super().__init__(public_app, data_dir, project=_project)

    async def __call__(self, scope, receive, send):
        if (
            scope["type"] != "http"
            or scope["method"] != "POST"
            or scope["path"] not in ("/", "/mcp")
        ):
            await super().__call__(scope, receive, send)
            return
        data = bytearray()
        try:
            with fail_after(5):
                while True:
                    entry = await receive()
                    if entry["type"] != "http.request":
                        return
                    chunk = entry.get("body", b"")
                    if len(data) + len(chunk) > _MAX_REQUEST_BYTES:
                        await reply(send, 413, {"error": "REQUEST_TOO_LARGE"})
                        return
                    data.extend(chunk)
                    if not entry.get("more_body"):
                        break
        except TimeoutError:
            await reply(send, 408, {"error": "REQUEST_TIMEOUT"})
            return
        try:
            request = json.loads(
                data.decode("utf-8"),
                object_pairs_hook=_unique_pairs,
                parse_constant=_non_json_number,
            )
            error = _mcp_frame_error(request)
        except (ValueError, TypeError, RecursionError):
            await reply(send, 400, _rpc_error(None, -32700, "Request unavailable."))
            return
        if error is not None:
            await reply(send, 200, error)
            return

        sent = False

        async def replay():
            nonlocal sent
            if sent:
                return await receive()
            sent = True
            return {"type": "http.request", "body": bytes(data), "more_body": False}

        started = False

        async def dispatch(event):
            nonlocal started
            if event["type"] == "http.response.start":
                started = True
            await send(event)

        try:
            ingress = BaseIngress(
                _checked_runtime(self.public_app, request), self.data_dir, project=_project
            )
            await ingress(scope, replay, dispatch)
        except Exception:
            if started:
                raise
            await reply(send, 502, {"error": "PUBLIC_RESULT_UNAVAILABLE"})


if __name__ == "__main__":
    import uvicorn

    data_dir = Path("/opt/chiron/public-data")
    uvicorn.run(
        ManagedIngress(create_app(data_dir), data_dir),
        host="0.0.0.0",
        port=8000,
        proxy_headers=False,
        access_log=False,
        ws="none",
        limit_concurrency=64,
    )
