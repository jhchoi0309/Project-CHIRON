"""Managed HTTPS ingress from the approved CHIRON build.5 source."""

import json

from chiron.integrations.remote_guard import reply


async def serve_mcp(app, scope, receive, send, project, response_limit):
    request_bytes = bytearray()
    start = None

    async def capture():
        event = await receive()
        remaining = 65536 - len(request_bytes)
        if event["type"] == "http.request" and remaining:
            request_bytes.extend(event.get("body", b"")[:remaining])
        return event

    async def publish(event):
        nonlocal start
        if event["type"] == "http.response.start":
            start = event
            return
        body = event.get("body", b"")
        if event.get("more_body") or start is None:
            await reply(send, 502, {"error": "PUBLIC_RESULT_UNAVAILABLE"})
            return
        if body:
            try:
                response = json.loads(body)
                if response.get("jsonrpc") == "2.0":
                    try:
                        request = json.loads(request_bytes)
                    except (ValueError, RecursionError):
                        request = None
                    response = project(request, response)
                    body = json.dumps(response, ensure_ascii=False, separators=(",", ":")).encode()
            except (ValueError, TypeError, AttributeError, KeyError, RecursionError):
                await reply(send, 502, {"error": "PUBLIC_RESULT_UNAVAILABLE"})
                return
        if response_limit is not None and len(body) > response_limit:
            await reply(send, 503, {"error": "RESPONSE_LIMIT"})
            return
        headers = [(key, val) for key, val in start.get("headers", []) if key != b"content-length"]
        headers.append((b"content-length", str(len(body)).encode("ascii")))
        await send({**start, "headers": headers})
        await send({**event, "body": body})

    await app(scope, capture, publish)


class ManagedIngress:
    def __init__(self, public_app, project, *, response_limit=None):
        self.public_app = public_app
        self.project = project
        self.response_limit = response_limit

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.public_app(scope, receive, send)
            return
        path = scope["path"]
        if path == "/":
            path = "/healthz" if scope["method"] == "GET" else "/mcp"
        if path not in ("/mcp", "/healthz", "/readyz"):
            await reply(send, 404, {"error": "NOT_FOUND"})
            return

        headers = scope["headers"]
        if sum(name == b"host" for name, _ in headers) != 1:
            await reply(send, 400, {"error": "INVALID_HOST"})
            return
        if any(name == b"origin" for name, _ in headers):
            await reply(send, 403, {"error": "INVALID_ORIGIN"})
            return
        if any(name == b"mcp-session-id" for name, _ in headers):
            await reply(send, 400, {"error": "INVALID_SESSION"})
            return
        allowed_headers = {
            b"accept",
            b"content-type",
            b"content-length",
            b"content-encoding",
            b"mcp-protocol-version",
        }
        forwarded = [(name, value) for name, value in headers if name in allowed_headers]
        forwarded.append((b"host", b"127.0.0.1:8787"))
        local = {
            **scope,
            "path": path,
            "raw_path": path.encode("ascii"),
            "client": ("127.0.0.1", 0),
            "headers": forwarded,
        }
        if path == "/mcp" and scope["method"] == "POST":
            await serve_mcp(
                self.public_app, local, receive, send, self.project, self.response_limit
            )
        else:
            await self.public_app(local, receive, send)
