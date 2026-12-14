"""Check the integrated source identity and all closed projections, offline or via loopback."""

import json
import sys
from hashlib import sha256
from itertools import permutations
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener

from catalog042 import NOTICE_IDS
from gateway042 import APPROVED, OPERATIONS, TOOLS, VERSION, call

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
    require(fingerprint == "757f699f38b26ac1e8ea1526b87ad90362f0f16fb1238c8d8034a0c19348ff42")
    for file, expected in {
        "official_seed.py": "8e4956d6c12bfd489a112235e461a8c80ec197869b886f543e85a1d51ac026fa",
        "copilot_v040.py": "6c0fa26d1eaf86ffecb0205ce8df4eee91150ef18cedeb6da37682bfb6453392",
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
        require(
            [item["name"] for item in rpc("tools/list", {})["tools"]]
            == [tool["name"] for tool in TOOLS]
        )
        try:
            build_opener(ProxyHandler({})).open("http://127.0.0.1:8000/mcp/personal", timeout=5)
        except HTTPError as exc:
            require(exc.code == 404)
        else:
            raise RuntimeError("Private route exposed")

    def invoke(name, args):
        params = {"name": name, "arguments": args}
        return rpc("tools/call", params) if tcp else call(params)

    def structured(name, args):
        result = invoke(name, args)
        require(result["isError"] is False)
        require(json.loads(result["content"][0]["text"]) == result["structuredContent"])
        return result["structuredContent"]

    fixed_checks = 0
    for name, (field, choices, _, _) in OPERATIONS.items():
        for choice in choices:
            result = structured(name, {field: choice})
            require(digest(json_text(result)) == APPROVED[name][choice])
            fixed_checks += 1
        error = invoke(name, {field: "invalid-marker"})
        require(error["isError"] is True and "invalid-marker" not in json_text(error))
    comparison_checks = 0
    for pair in permutations(NOTICE_IDS, 2):
        result = structured("compare_official_deadlines", {"notice_ids": list(pair)})
        require([row["notice_id"] for row in result["items"]] == list(pair))
        comparison_checks += 1
    invalid = invoke("compare_official_deadlines", {"notice_ids": [NOTICE_IDS[0], NOTICE_IDS[0]]})
    require(invalid["isError"] is True)
    require(len(NOTICE_IDS) == 15)
    require(fixed_checks == 29 and comparison_checks == 210)
    print(
        json_text(
            {
                "version": VERSION,
                "tcp": tcp,
                "core_sha256": fingerprint,
                "catalog_count": len(NOTICE_IDS),
                "fixed_projections": fixed_checks,
                "deadline_comparisons": comparison_checks,
                "valid": fixed_checks + comparison_checks,
                "rejected": len(TOOLS),
            }
        )
    )


if __name__ == "__main__":
    verify(tcp=sys.argv[1:] == ["--tcp"])
