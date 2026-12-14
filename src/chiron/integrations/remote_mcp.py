"""Optional stateless MCP Streamable HTTP entry point."""

import argparse
import ipaddress
import json
import logging
import sqlite3
import sys
from contextlib import AsyncExitStack, asynccontextmanager
from pathlib import Path
from urllib.parse import urlsplit

from ..core import ChironError
from ..opportunities import OpportunityStore
from ..platform_runtime import data_directory
from ..service import Chiron
from .legacy_client import require_sdk
from .mcp_server import create_mcp
from .remote_guard import TransportGuard, reply
from .remote_settings import RemoteSettings


def create_app(
    data_dir: Path,
    settings: RemoteSettings | None = None,
    *,
    authorization=None,
    metrics=None,
    readiness=None,
    public_profile=None,
):
    """Create an ASGI app. Run its lifespan before using the MCP endpoint.

    An optional public profile supplies (version, handlers) for the public route only.
    The handlers share the same transport, readiness and read-only Core service.
    """
    require_sdk()
    from anyio import to_thread
    from mcp.server.transport_security import TransportSecuritySettings
    from starlette.applications import Starlette
    from starlette.middleware import Middleware
    from starlette.responses import JSONResponse
    from starlette.routing import Route

    settings = settings or RemoteSettings()
    root = Path(data_dir).expanduser().absolute()
    service = Chiron(root, public_read_only=True)
    servers = []

    def db_ready():
        try:
            store = OpportunityStore(root, read_only=True)
            with store.db.transaction() as connection:
                connection.execute(
                    "SELECT (SELECT id FROM opportunities LIMIT 1), (SELECT id FROM sources LIMIT 1)"
                ).fetchone()
        except (OSError, ValueError, sqlite3.Error, ChironError):
            return False
        if readiness is None:
            return True
        try:
            return bool(readiness())
        except Exception:
            return False

    async def can_serve():
        return app.state.running and await to_thread.run_sync(db_ready, abandon_on_cancel=True)

    class Endpoint:
        def __init__(self, path, auth):
            opts = dict(
                stateless_http=True,
                json_response=True,
                streamable_http_path=path,
                max_request_body_size=settings.max_request_bytes,
                transport_security=TransportSecuritySettings(
                    enable_dns_rebinding_protection=True,
                    allowed_hosts=list(settings.hosts),
                    allowed_origins=list((*settings.origins, *settings.allowed_origins)),
                ),
            )
            server = create_mcp(
                service,
                collection=True,
                http_settings=opts,
                remote_auth=auth,
                public_profile=public_profile if auth is None else None,
            )
            self.application = server.streamable_http_app()
            servers.append(server)

        async def __call__(self, scope, receive, send):
            if not await can_serve():
                await reply(send, 503, {"error": "NOT_READY"})
                return
            await self.application(scope, receive, send)

    async def health(request):
        return JSONResponse({"status": "alive"})

    async def ready(request):
        ok = await can_serve()
        return JSONResponse(
            {"status": "ready" if ok else "unavailable"}, status_code=200 if ok else 503
        )

    routes = [
        Route("/healthz", health, methods=["GET"]),
        Route("/readyz", ready, methods=["GET"]),
        Route("/mcp", Endpoint("/mcp", None)),
    ]
    if authorization is not None:
        path = "/mcp/personal"
        if not settings.public_url or str(authorization.resource) != settings.public_url + path:
            raise ValueError("The protected resource must match the configured public HTTPS URL")

        async def metadata(request):
            return JSONResponse(authorization.metadata())

        routes += [
            Route(path, Endpoint(path, authorization)),
            Route(urlsplit(str(authorization.metadata_url)).path, metadata, methods=["GET"]),
        ]

    @asynccontextmanager
    async def lifespan(application):
        async with AsyncExitStack() as stack:
            for server in servers:
                await stack.enter_async_context(server.session_manager.run())
            application.state.running = True
            try:
                yield
            finally:
                application.state.running = False

    app = Starlette(
        routes=routes,
        lifespan=lifespan,
        middleware=[
            Middleware(
                TransportGuard, settings=settings, authorization=authorization, metrics=metrics
            )
        ],
    )
    app.router.redirect_slashes = False
    app.state.running = False
    return app


def main(argv=None):
    parser = argparse.ArgumentParser(prog="chiron-remote-mcp", description=__doc__)
    parser.add_argument("--data-dir", type=Path)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8787)
    parser.add_argument("--public-url", help="External HTTPS origin, without a path")
    parser.add_argument(
        "--allow-network", action="store_true", help="Allow a non-loopback TLS bind"
    )
    parser.add_argument(
        "--tls-proxy", action="store_true", help="Use TLS termination at a loopback reverse proxy"
    )
    parser.add_argument("--tls-cert", type=Path)
    parser.add_argument("--tls-key", type=Path)
    parser.add_argument("--allow-origin", action="append", default=[])
    parser.add_argument("--max-request-bytes", type=int, default=65536)
    parser.add_argument("--max-response-bytes", type=int, default=4 * 1024 * 1024)
    parser.add_argument("--timeout-seconds", type=float, default=15)
    parser.add_argument("--concurrency", type=int, default=8)
    parser.add_argument("--requests-per-minute", type=int, default=120)
    parser.add_argument("--user-requests-per-minute", type=int, default=60)
    opts = parser.parse_args(argv)
    try:
        settings = RemoteSettings(
            host=opts.host,
            port=opts.port,
            public_url=opts.public_url,
            allow_network=opts.allow_network,
            tls_proxy=opts.tls_proxy,
            certfile=opts.tls_cert,
            keyfile=opts.tls_key,
            allowed_origins=tuple(opts.allow_origin),
            max_request_bytes=opts.max_request_bytes,
            max_response_bytes=opts.max_response_bytes,
            timeout_seconds=opts.timeout_seconds,
            concurrency=opts.concurrency,
            requests_per_minute=opts.requests_per_minute,
            user_requests_per_minute=opts.user_requests_per_minute,
        )
        app = create_app(data_directory(opts.data_dir), settings)
        import uvicorn

        # Upstream diagnostics may include client-supplied fields. Operators can
        # export status/latency through the metadata-only ASGI metrics hook.
        sdk_logger = logging.getLogger("mcp")
        sdk_logger.handlers[:] = [logging.NullHandler()]
        sdk_logger.propagate = False
        uvicorn.run(
            app,
            host=str(ipaddress.ip_address(settings.host)),
            port=settings.port,
            ws="none",
            lifespan="on",
            workers=1,
            timeout_graceful_shutdown=30,
            timeout_keep_alive=5,
            proxy_headers=False,
            access_log=False,
            log_level="warning",
            server_header=False,
            ssl_certfile=settings.certfile,
            ssl_keyfile=settings.keyfile,
        )
    except (ChironError, OSError, ValueError) as exc:
        print(
            json.dumps(
                {
                    "error": exc.code if isinstance(exc, ChironError) else "REMOTE_CONFIGURATION",
                    "message": "Check network policy, runtime dependencies and TLS files",
                }
            ),
            file=sys.stderr,
        )
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
