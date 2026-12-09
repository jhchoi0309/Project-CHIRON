"""Bounded, stateless JSON responses for the read-only Streamable HTTP MCP tools."""

import asyncio
import json
import re
from pathlib import Path

from catalog042 import GROUPS, KIND, MAX_RECORDS, NOTICE_IDS, REQUIREMENT_LABELS, compare, pinned_json
from evidence042 import OPERATIONS

from chiron.core import digest, json_text
from chiron.integrations.remote_guard import Refused, headers_for, read_body, reply

VERSION = "0.4.2-contest.2"
PROTOCOLS = ("2025-11-25", "2025-06-18", "2025-03-26")
# Review each complete, fixed result. Comparisons compose exactly two approved
# notice projections using typed dates and a closed set of ordering outcomes.
APPROVED = pinned_json(Path(__file__).with_name("approved042.json"), "21adaa54bebef6edf65fa94bb399293099abee7cab97d353666eea0dab77d398")


def _object(**fields):
    return {
        "type": "object",
        "properties": fields,
        "required": list(fields),
        "additionalProperties": False,
    }


def _array(item, maximum, minimum=1):
    return {"type": "array", "minItems": minimum, "maxItems": maximum, "items": item}


_S = {"type": "string", "maxLength": 500}
_OPT = {"anyOf": [_S, {"type": "null"}]}
_SHA = {"type": "string", "pattern": "^[0-9a-f]{64}$"}
_NO = {"const": False}
_SYN = {"const": "synthetic"}
_UNKNOWN = {"const": "NEEDS_VERIFICATION"}
_ORIGIN = {"const": "publisher_snapshot"}
_DEADLINE_FIELDS = {
    "notice_id": {"enum": list(NOTICE_IDS)},
    "title": _S,
    "category": {"enum": list(KIND)},
    "publisher": _S,
    "official_url": _S,
    "observed_at": _S,
    "application_deadline": _S,
    "deadline_precision": {"enum": ["date", "datetime"]},
    "documents_and_consent_deadline": _OPT,
    "snapshot_revision": _SHA,
}
_NOTICE = _object(
    **_DEADLINE_FIELDS,
    source_id=_S,
    published_at=_OPT,
    starts_at=_OPT,
    window_at_observation=_S,
    eligibility_evidence={"enum": ["PARTIAL", "UNVERIFIED"]},
    attachments=_S,
    eligibility=_UNKNOWN,
)
_COMPARE = "compare_official_deadlines"
_PREPARE = "prepare_official_application"
_OUTPUTS = {
    "find_official_notices": _object(
        origin=_ORIGIN,
        live=_NO,
        total_scope={"const": MAX_RECORDS},
        group={"enum": list(GROUPS)},
        ordering={"const": "APPLICATION_DATE_KST"},
        items=_array(_NOTICE, MAX_RECORDS),
    ),
    _COMPARE: _object(
        origin=_ORIGIN,
        live=_NO,
        comparison={
            "enum": ["FIRST_EARLIER", "SECOND_EARLIER", "SAME_TIMESTAMP", "SAME_DAY_TIME_UNVERIFIED"],
        },
        items=_array(_object(**_DEADLINE_FIELDS), 2, 2),
    ),
    _PREPARE: _object(
        origin=_ORIGIN,
        live=_NO,
        notice=_NOTICE,
        requirements=_array(
            _object(code={"enum": list(REQUIREMENT_LABELS)}, check=_S, evidence={"const": "PARTIAL"}),
            len(REQUIREMENT_LABELS),
            0,
        ),
        next_steps=_array(_S, 3, 3),
        eligibility=_UNKNOWN,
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
_READ_ONLY = {
    "readOnlyHint": True,
    "destructiveHint": False,
    "openWorldHint": False,
    "idempotentHint": True,
}
TOOLS = [
    {
        "name": name,
        "description": label,
        "inputSchema": _object(**{field: {"type": "string", "enum": list(choices)}}),
        "outputSchema": _OUTPUTS[name],
        "annotations": _READ_ONLY,
    }
    for name, (field, choices, _, label) in OPERATIONS.items()
]
TOOLS.insert(
    1,
    {
        "name": _COMPARE,
        "description": "검색 결과에서 고른 두 공식 공고의 신청 마감과 증빙 마감을 비교합니다.",
        "inputSchema": _object(
            notice_ids=_array({"type": "string", "enum": list(NOTICE_IDS)}, 2, 2) | {"uniqueItems": True},
        ),
        "outputSchema": _OUTPUTS[_COMPARE],
        "annotations": _READ_ONLY,
    },
)
_FAILED = {"isError": True, "content": [{"type": "text", "text": "RESULT_UNAVAILABLE"}]}


def _approved_result(name, params):
    field, choices, handler, _ = OPERATIONS[name]
    if set(params) != {field} or not isinstance(params[field], str) or params[field] not in choices:
        raise ValueError("Unknown selection")
    choice = params[field]
    result = handler(choice)
    if digest(json_text(result)) != APPROVED[name][choice]:
        raise ValueError("Unapproved projection")
    return result


def _compare_result(args):
    keys = args.get("notice_ids")
    if set(args) != {"notice_ids"} or not isinstance(keys, list) or len(keys) != 2 or keys[0] == keys[1]:
        raise ValueError("Select two distinct notices")
    first, second = [_approved_result(_PREPARE, {"notice_id": key}) for key in keys]
    return compare(first, second)


def call(params):
    if set(params) != {"name", "arguments"} or not isinstance(params["name"], str):
        return _FAILED
    name, args = params["name"], params["arguments"]
    if not isinstance(args, dict):
        return _FAILED
    try:
        result = _compare_result(args) if name == _COMPARE else _approved_result(name, args)
        text = json_text(result)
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
        if "origin" in headers:
            raise Refused(403, "ORIGIN_NOT_ALLOWED")
        if (
            not headers.get("host")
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
