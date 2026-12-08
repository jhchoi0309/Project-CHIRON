"""Bounded, stateless JSON responses for three read-only Streamable HTTP MCP tools."""

import asyncio
import json
import re

from evidence042 import OPERATIONS

from chiron.core import digest, json_text
from chiron.integrations.remote_guard import Refused, headers_for, read_body, reply

VERSION = "0.4.2-contest.1"
PROTOCOLS = ("2025-11-25", "2025-06-18", "2025-03-26")
# All choices are closed. Pinned hashes bind the complete projection,
# including role, source identity, revision, typed decisions, answers and dates.
APPROVED = {
    "national_aid": "4b0daf56a7f63cd7c9b35bf3fefb4ad86a43d41a324d7dd5086f031a89d1bf7a",
    "university_scholarships": "f4123cb1f2c4f65ab0ebcd6993685c863dfa8a33cb556cbaef53fc755ade53e8",
    "internships": "8a521ffeecf0a869d4fe995d77e2fe47f8752f1802f9b19cee0ebd23203bcfdd",
    "employment": "53d1a6748395f6c26016de8a06da9fb2befa3a7323515a48df39b2fd9fbe4b47",
    "missing_letter": "f57bfa4afaae1f701d8330d650a64fbb3750a0c14112809de742c62988f9c772",
    "verified_letter": "68b61beab6dea91761649a7247c732e6be4be48eac229b038c6f7b1c34e4ddd8",
    "revised_notice": "edefa0679659fedf85b04fdacd067f66f940b125d005bc7d60332e27c3ebfd01",
    "missing_attachment": "80ca874b0cfb4dcfd9584ce75f28fa5a7fe4a3eb5efae3c60eaf1a3900a10371",
    "quality_engineer": "9113bd1b6e0aaacd5fcbe6a94fee23d28b7546d864e0bcba9afa069056ec9bb1",
    "customer_support": "c86e05136958ca0b7165719ce13b58feb9487dab0a3f021a1758fa9fac4f2d35",
}


def _object(**fields):
    return {
        "type": "object",
        "properties": fields,
        "required": list(fields),
        "additionalProperties": False,
    }


def _array(item, maximum):
    return {"type": "array", "minItems": 1, "maxItems": maximum, "items": item}


_S = {"type": "string", "maxLength": 500}
_OPT = {"anyOf": [_S, {"type": "null"}]}
_SHA = {"type": "string", "pattern": "^[0-9a-f]{64}$"}
_NO = {"const": False}
_SYN = {"const": "synthetic"}
_UNKNOWN = {"const": "NEEDS_VERIFICATION"}
_OUTPUTS = {
    "find_official_notices": _object(
        origin={"const": "publisher_snapshot"},
        live=_NO,
        total_scope={"const": 7},
        items=_array(
            _object(
                notice_id=_S,
                title=_S,
                official_url=_S,
                observed_at=_S,
                starts_at=_OPT,
                application_deadline=_S,
                deadline_precision=_S,
                documents_and_consent_deadline=_OPT,
                eligibility_evidence=_S,
                attachments=_S,
                eligibility=_UNKNOWN,
            ),
            2,
        ),
    ),
    "check_synthetic_readiness": {
        "type": "object",
        "oneOf": [
            _object(
                origin=_SYN,
                case=_S,
                as_of=_S,
                source_revision=_SHA,
                proof_revision=_OPT,
                deadline=_S,
                enrollment=_S,
                department_head_letter=_S,
                eligibility=_S,
                readiness=_S,
                next_step=_S,
            ),
            _object(
                origin=_SYN,
                case={"const": "missing_attachment"},
                evidence=_S,
                condition=_S,
                source_line={"const": 3},
                document_sha256=_SHA,
                missing_attachments={"const": 1},
                eligibility=_UNKNOWN,
                next_step=_S,
            ),
        ],
    },
    "prepare_synthetic_application": _object(
        origin=_SYN,
        role=_S,
        draft_sha256=_SHA,
        draft_kinds=_array(_S, 4),
        questions=_array(_object(question=_S, experience=_S, answer=_S), 2),
        tone_edit={"const": "verified"},
        numeric_edit={"const": "rejected"},
        applied=_NO,
        download_available=_NO,
    ),
}
TOOLS = [
    {
        "name": name,
        "description": label,
        "inputSchema": _object(**{field: {"type": "string", "enum": list(choices)}}),
        "outputSchema": _OUTPUTS[name],
        "annotations": {
            "readOnlyHint": True,
            "destructiveHint": False,
            "openWorldHint": False,
            "idempotentHint": True,
        },
    }
    for name, (field, choices, _, label) in OPERATIONS.items()
]
_FAILED = {"isError": True, "content": [{"type": "text", "text": "RESULT_UNAVAILABLE"}]}


def call(params):
    if set(params) != {"name", "arguments"} or not isinstance(params["name"], str):
        return _FAILED
    operation = OPERATIONS.get(params["name"])
    args = params["arguments"]
    if not operation or not isinstance(args, dict):
        return _FAILED
    field, choices, handler, _ = operation
    if set(args) != {field} or args[field] not in choices:
        return _FAILED
    choice = args[field]
    try:
        result = handler(choice)
        text = json_text(result)
        if digest(text) != APPROVED[choice]:
            return _FAILED
        return {
            "isError": False,
            "structuredContent": json.loads(text),
            "content": [{"type": "text", "text": text}],
        }
    except Exception:
        return _FAILED


def _unique(pairs):
    result = dict(pairs)
    if len(pairs) != len(result):
        raise ValueError("Duplicate field")
    return result


def _non_integer(_):
    raise ValueError("Unsupported number")


def _error(code, identifier=None):
    return {"jsonrpc": "2.0", "id": identifier, "error": {"code": code, "message": "UNAVAILABLE"}}


async def dispatch(frame):
    if (
        not isinstance(frame, dict)
        or frame.get("jsonrpc") != "2.0"
        or frame.keys() - {"jsonrpc", "id", "method", "params"}
    ):
        return _error(-32600)
    method, ident, params = frame.get("method"), frame.get("id"), frame.get("params", {})
    if method == "notifications/initialized" and "id" not in frame and params == {}:
        return None
    if not (
        type(ident) is int
        and 0 <= ident < 2**53
        or isinstance(ident, str)
        and re.fullmatch(r"[0-9]{1,16}|[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", ident)
    ):
        return _error(-32600)
    if not isinstance(params, dict):
        return _error(-32602, ident)
    if method == "initialize":
        if (
            set(params) != {"capabilities", "clientInfo", "protocolVersion"}
            or not isinstance(params["clientInfo"], dict)
            or not isinstance(params["capabilities"], dict)
            or not isinstance(params["protocolVersion"], str)
        ):
            return _error(-32602, ident)
        version = params["protocolVersion"]
        result = {
            "protocolVersion": version if version in PROTOCOLS else PROTOCOLS[0],
            "serverInfo": {"name": "CHIRON", "version": VERSION},
            "capabilities": {"tools": {"listChanged": False}},
        }
    elif method == "ping" and not params:
        result = {}
    elif method == "tools/list" and not params:
        result = {"tools": TOOLS}
    elif method == "tools/call":
        result = await asyncio.to_thread(call, params)
    else:
        return _error(-32601, ident)
    return {"jsonrpc": "2.0", "id": ident, "result": result}


async def app(scope, receive, send):
    if scope["type"] != "http":
        raise RuntimeError("HTTP only")
    try:
        headers = headers_for(scope)
        if (
            not headers.get("host")
            or "origin" in headers
            or scope.get("query_string")
            or any(key in headers for key in ("content-encoding", "mcp-session-id"))
            or headers.get("mcp-protocol-version", PROTOCOLS[0]) not in PROTOCOLS
        ):
            raise Refused(400, "INVALID_REQUEST")
        path, method = scope["path"], scope["method"]
        if method == "GET" and path in ("/", "/readyz", "/healthz"):
            return await reply(send, 200, {"status": "ok", "version": VERSION})
        if path not in ("/", "/mcp"):
            raise Refused(404, "NOT_FOUND")
        if method != "POST":
            raise Refused(405, "METHOD_NOT_ALLOWED")
        if (
            sum(key == b"content-type" for key, _ in scope["headers"]) != 1
            or headers["content-type"].split(";")[0].strip().lower() != "application/json"
        ):
            raise Refused(415, "JSON_REQUIRED")
        async with asyncio.timeout(5):
            raw = await read_body(receive, 16384)
        frame = json.loads(
            raw.decode(),
            object_pairs_hook=_unique,
            parse_constant=_non_integer,
            parse_float=_non_integer,
        )
        response = await dispatch(frame)
    except Refused as exc:
        return await reply(send, exc.status, {"error": "UNAVAILABLE"})
    except TimeoutError:
        return await reply(send, 408, {"error": "TIMEOUT"})
    except (ValueError, TypeError, RecursionError):
        return await reply(send, 400, _error(-32700))
    except Exception:
        return await reply(send, 500, {"error": "UNAVAILABLE"})
    if response is None:
        await send({"type": "http.response.start", "status": 202, "headers": []})
        return await send({"type": "http.response.body", "body": b""})
    return await reply(send, 200, response)
