"""Check the integrated source identity and all closed projections, offline or via loopback."""

import json
import sys
from hashlib import sha256
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener

from gateway042 import APPROVED, OPERATIONS, VERSION, call

from chiron.core import digest, json_text


def require(ok):
    if not ok:
        raise RuntimeError("Competition verification failed")


def verify_source():
    files = sorted(p for p in Path("src/chiron").rglob("*") if p.suffix in {".py", ".sql"})
    fingerprint = sha256(
        b"".join(p.as_posix().encode() + b"\0" + sha256(p.read_bytes()).digest() for p in files)
    ).hexdigest()
    require(len(files) == 132)
    require(fingerprint == "97d17b160c0836bab10b7d08d908d9466b7c8909ccf70ee21bd6414ac0c3ab86")
    for file, expected in {
        "official_seed.py": "8e4956d6c12bfd489a112235e461a8c80ec197869b886f543e85a1d51ac026fa",
        "copilot_v040.py": "3340e9c7542f7146dda6913efdc0e1027125bd46378c345971eb16be4ff3f128",
    }.items():
        require(digest((Path("deploy/be-my-agent") / file).read_bytes()) == expected)
    return fingerprint


def rpc(method, params):
    request = Request(
        "http://127.0.0.1:8000/mcp",
        data=json_text({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode(),
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        },
    )
    with build_opener(ProxyHandler({})).open(request, timeout=15) as response:
        frame = json.load(response)
    require(frame["id"] == 1 and frame["jsonrpc"] == "2.0")
    return frame["result"]


def verify(tcp=False):
    fingerprint = verify_source()
    if tcp:
        init = rpc(
            "initialize",
            {
                "protocolVersion": "2025-11-25",
                "capabilities": {},
                "clientInfo": {"name": "contest-test", "version": "1"},
            },
        )
        require(init["serverInfo"]["version"] == VERSION)
        require([item["name"] for item in rpc("tools/list", {})["tools"]] == list(OPERATIONS))
        try:
            build_opener(ProxyHandler({})).open("http://127.0.0.1:8000/mcp/personal", timeout=5)
        except HTTPError as exc:
            require(exc.code == 404)
        else:
            raise RuntimeError("Private route exposed")
    checks = 0
    for name, (field, choices, _, _) in OPERATIONS.items():
        for choice in choices:
            params = {"name": name, "arguments": {field: choice}}
            result = rpc("tools/call", params) if tcp else call(params)
            require(result["isError"] is False)
            require(json.loads(result["content"][0]["text"]) == result["structuredContent"])
            require(digest(json_text(result["structuredContent"])) == APPROVED[choice])
            checks += 1
        invalid = {"name": name, "arguments": {field: "invalid-marker"}}
        error = rpc("tools/call", invalid) if tcp else call(invalid)
        require(error["isError"] is True and "invalid-marker" not in json_text(error))
    require(checks == 10)
    print(
        json_text(
            {
                "version": VERSION,
                "tcp": tcp,
                "core_sha256": fingerprint,
                "valid": checks,
                "rejected": len(OPERATIONS),
            }
        )
    )


if __name__ == "__main__":
    verify(tcp=sys.argv[1:] == ["--tcp"])
