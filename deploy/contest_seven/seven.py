"""Serve the original seven-tool public contract using the unchanged Core."""

import json
import logging
from hashlib import sha256

from catalog_seven import PUBLIC_DATA, REVIEWED_DATES, references
from contest_output import DESCRIPTIONS, result_envelope, safe_envelope, safe_result
from managed_compat import ManagedIngress

from chiron.core import EvidenceStatus
from chiron.integrations.remote_guard import read_body, reply
from chiron.integrations.remote_mcp import create_app as create_core_app
from chiron.integrations.remote_settings import RemoteSettings

MANIFEST = "2c97ab4e287423b1d23cfd7921ee73d1a5f78ab6e972c154910cb9fed29f8c9a"
REQUEST_LIMIT = 16_384
CORE_BUFFER_LIMIT = 262_144
PUBLIC_RESPONSE_LIMIT = 65_536


def manifest_sha256(tools):
    return sha256(json.dumps(tools, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def disallowed_call(request):
    if (
        not isinstance(request, dict)
        or request.get("jsonrpc") != "2.0"
        or request.get("method") != "tools/call"
    ):
        return False
    params = request.get("params")
    if not isinstance(params, dict):
        return False
    name = params.get("name")
    if not isinstance(name, str) or name not in DESCRIPTIONS:
        return True
    if name == "get_opportunity_evidence":
        arguments = params.get("arguments")
        return not isinstance(arguments, dict) or arguments.keys() != {"opportunity_id"}
    return False


class PublicToolBoundary:
    """Check exposed actions after HTTP guards and before Native Core dispatch."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        body = await read_body(receive, REQUEST_LIMIT)
        try:
            request = json.loads(body)
        except (ValueError, RecursionError):
            request = None
        if disallowed_call(request):
            if "id" not in request:
                await send({"type": "http.response.start", "status": 202, "headers": []})
                await send({"type": "http.response.body", "body": b""})
            elif type(request["id"]) in (str, int):
                await reply(send, 200, result_envelope(request, None))
            else:
                await reply(
                    send,
                    400,
                    {
                        "jsonrpc": "2.0",
                        "id": None,
                        "error": {
                            "code": -32600,
                            "message": "Request unavailable.",
                        },
                    },
                )
            return

        first = True

        async def replay():
            nonlocal first
            if first:
                first = False
                return {"type": "http.request", "body": body, "more_body": False}
            return await receive()

        await self.app(scope, replay, send)


def with_reviewed_dates(item):
    fields = item["evidence"]
    updates = {}
    for name, evidence in fields.items():
        review = REVIEWED_DATES.get((item["official_url"], name))
        if (
            review is not None
            and evidence["status"] == EvidenceStatus.PARTIAL
            and evidence["value"] == review.value
        ):
            updates[name] = evidence | {
                "locator": review.locator,
                "url": review.supporting_url or item["official_url"],
            }
    return item | {"evidence": fields | updates} if updates else item


def create_app(data_dir):
    known_records, known_sources = references()

    def project(tool, data):
        result = safe_result(tool, data, catalog=known_records, source_names=known_sources)
        if result is None:
            return None
        if tool == "search_opportunities":
            return result | {"items": [with_reviewed_dates(item) for item in result["items"]]}
        if tool in ("get_opportunity", "get_opportunity_evidence"):
            return with_reviewed_dates(result)
        return result

    def envelope(request, response):
        result = safe_envelope(request, response, project=project)
        if request.get("method") == "tools/list" and "result" in result:
            tools = result["result"]["tools"]
            if manifest_sha256(tools) != MANIFEST:
                return {
                    "jsonrpc": "2.0",
                    "id": response.get("id"),
                    "error": {
                        "code": -32600,
                        "message": "Request unavailable.",
                    },
                }
        return result

    app = create_core_app(
        data_dir,
        RemoteSettings(max_request_bytes=REQUEST_LIMIT, max_response_bytes=CORE_BUFFER_LIMIT),
    )
    route = next(route for route in app.routes if route.path == "/mcp")
    route.app = PublicToolBoundary(route.app)
    return ManagedIngress(app, envelope, response_limit=PUBLIC_RESPONSE_LIMIT)


if __name__ == "__main__":
    import uvicorn

    sdk_logger = logging.getLogger("mcp")
    sdk_logger.handlers[:] = [logging.NullHandler()]
    sdk_logger.propagate = False
    uvicorn.run(
        create_app(PUBLIC_DATA),
        host="0.0.0.0",
        port=8000,
        proxy_headers=False,
        access_log=False,
        ws="none",
    )
