"""Exercise the adapter's tool contract with a real MCP client."""

import asyncio
import json
import tempfile
import unittest
from itertools import permutations
from pathlib import Path
from unittest.mock import patch

import catalog042
import evidence042
import gateway042 as gateway
import httpx
from jsonschema import Draft202012Validator
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

from chiron.core import digest, json_text

URL = "http://localhost/mcp"
MARKER = "private-test-marker-042"
FIND = "find_official_notices"
COMPARE = "compare_official_deadlines"
PREPARE = "prepare_official_application"
COPILOT = "prepare_synthetic_application"
TOOLS = [FIND, COMPARE, PREPARE, "check_synthetic_readiness", COPILOT]


def rpc(name, arguments):
    return {
        "jsonrpc": "2.0",
        "id": 7,
        "method": "tools/call",
        "params": {"name": name, "arguments": arguments},
    }


class ContestTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.client = httpx.AsyncClient(transport=httpx.ASGITransport(app=gateway.app))
        self.addAsyncCleanup(self.client.aclose)

    async def test_sdk_all_advertised_operations(self):
        async with (
            streamable_http_client(URL, http_client=self.client) as (rx, tx, _),
            ClientSession(rx, tx) as session,
        ):
            info = await session.initialize()
            self.assertEqual(info.serverInfo.version, "0.4.2-contest.3")
            self.assertIsNone(info.capabilities.resources)
            tools = (await session.list_tools()).tools
            self.assertEqual([item.name for item in tools], TOOLS)
            visited = set()
            comparisons = 0
            for tool in tools:
                self.assertTrue(tool.annotations.readOnlyHint)
                self.assertFalse(tool.annotations.openWorldHint)
                for schema in (tool.inputSchema, tool.outputSchema):
                    Draft202012Validator.check_schema(schema)
                (field,) = tool.inputSchema["required"]
                self.assertFalse(tool.inputSchema["additionalProperties"])
                field_schema = tool.inputSchema["properties"][field]
                choices = (
                    (list(pair) for pair in permutations(field_schema["items"]["enum"], 2))
                    if tool.name == COMPARE
                    else field_schema["enum"]
                )
                output_schema = Draft202012Validator(tool.outputSchema)
                for choice in choices:
                    item = await session.call_tool(tool.name, {field: choice})
                    self.assertFalse(item.isError, choice)
                    self.assertEqual(len(item.content), 1)
                    self.assertEqual(json.loads(item.content[0].text), item.structuredContent)
                    output_schema.validate(item.structuredContent)
                    if tool.name == COMPARE:
                        self.assertEqual(
                            [r["notice_id"] for r in item.structuredContent["items"]], choice
                        )
                        comparisons += 1
                    else:
                        self.assertEqual(
                            digest(json_text(item.structuredContent)),
                            gateway.APPROVED[tool.name][choice],
                        )
                        visited.add((tool.name, choice))
            expected = {
                (name, choice) for name, choices in gateway.APPROVED.items() for choice in choices
            }
            self.assertEqual(visited, expected)
            self.assertEqual((len(visited), comparisons), (29, 210))

    async def test_official_eligibility_is_never_inferred(self):
        all_results = evidence042.lookup("all")
        rows = all_results["items"]
        refs = [row["publisher_reference"] for row in rows]
        self.assertEqual(len({ref["official_url"] for ref in refs}), 15)
        self.assertEqual(set(catalog042.KIND), {row["category"] for row in rows})
        self.assertEqual(len(evidence042.lookup("competitions")["items"]), 3)
        self.assertEqual(len(evidence042.lookup("extracurricular")["items"]), 2)
        self.assertTrue(all(row["eligibility"] == "NEEDS_VERIFICATION" for row in rows))
        self.assertTrue(all(ref["official_url"].startswith("https://") for ref in refs))
        self.assertFalse(all_results["live"])
        dates = [row["application_deadline"][:10] for row in rows]
        self.assertEqual(dates, sorted(dates))
        for row in evidence042.lookup("national_aid")["items"]:
            self.assertEqual(row["application_deadline"], "2027-01-07T18:00:00+09:00")
            self.assertEqual(row["documents_and_consent_deadline"], "2027-01-14T18:00:00+09:00")

    async def test_metadata_and_publisher_reference_use_distinct_fields(self):
        request = {"jsonrpc": "2.0", "id": 7, "method": "tools/list"}
        with patch.object(catalog042, "catalog", side_effect=OSError("snapshot unavailable")):
            listed = await self.client.post(URL, json=request)
        tools = listed.json()["result"]["tools"]
        self.assertEqual([tool["name"] for tool in tools], TOOLS)
        metadata = json_text(tools)
        responses = (
            (FIND, {"group": "all"}, lambda result: result["items"]),
            (COMPARE, {"notice_ids": ["21508", "21507"]}, lambda result: result["items"]),
            (PREPARE, {"notice_id": "21508"}, lambda result: [result["notice"]]),
        )
        for tool, args, records in responses:
            response = await self.client.post(URL, json=rpc(tool, args))
            for notice in records(response.json()["result"]["structuredContent"]):
                ref = notice["publisher_reference"]
                self.assertEqual(set(ref), {"title", "publisher", "source_id", "official_url"})
                self.assertFalse(set(ref) & set(notice))
                for key in ("title", "publisher", "official_url"):
                    self.assertNotIn(ref[key], metadata)

    def test_publisher_label_and_source_host_are_checked(self):
        official = catalog042.pinned_json(catalog042._EXTRA, catalog042._EXTRA_SHA256)["records"][0]
        key = official["notice_id"]
        row, _ = catalog042._scope_row(
            key, official, official["source_id"], official["publisher"], official["requirements"]
        )
        self.assertEqual(row["title"], official["title"])
        for update in ({"title": ""}, {"official_url": "https://example.org/announcement"}):
            with self.subTest(update=update), self.assertRaises(ValueError):
                catalog042._scope_row(
                    key,
                    official | update,
                    official["source_id"],
                    official["publisher"],
                    official["requirements"],
                )

    async def test_deadline_comparison_preserves_precision_and_stage(self):
        for pair, expected in (
            (["21508", "21507"], "SAME_TIMESTAMP"),
            (["307829", "bor-1264"], "SAME_DAY_TIME_UNVERIFIED"),
            (["307616", "22012966"], "FIRST_EARLIER"),
            (["22012966", "307616"], "SECOND_EARLIER"),
            (["21530", "7914"], "FIRST_EARLIER"),
        ):
            response = await self.client.post(URL, json=rpc(COMPARE, {"notice_ids": pair}))
            result = response.json()["result"]["structuredContent"]
            self.assertEqual(result["comparison"], expected)
            self.assertEqual([item["notice_id"] for item in result["items"]], pair)
        for args in (
            {"notice_ids": ["21507", "21507"]},
            {"notice_ids": ["21507"]},
            {"notice_ids": ["21507", "21508", "7914"]},
            {"notice_ids": ["21507", MARKER]},
            {"notice_ids": ["21507", None]},
            {"notice_ids": ["21507", "21508"], "extra": MARKER},
        ):
            response = await self.client.post(URL, json=rpc(COMPARE, args))
            self.assertEqual(response.json()["result"], gateway._FAILED)
            self.assertNotIn(MARKER, response.text)

    async def test_official_preparation_binds_criteria_to_source_without_a_decision(self):
        selected = {
            "21530": {"startup_dorm_enrollment", "startup_dorm_age", "startup_dorm_documents"},
            "7914": {"smart_grid_topic", "application_form"},
            "307616": {"kins_intern_history", "degree_requirement", "full_time_availability"},
            "232656694": set(),
        }
        for notice_id, expected in selected.items():
            response = await self.client.post(URL, json=rpc(PREPARE, {"notice_id": notice_id}))
            result = response.json()["result"]["structuredContent"]
            self.assertEqual(result["eligibility"], "NEEDS_VERIFICATION")
            self.assertEqual(result["notice"]["notice_id"], notice_id)
            self.assertTrue(result["notice"]["snapshot_revision"])
            self.assertEqual({req["code"] for req in result["requirements"]}, expected)
            self.assertTrue(all(req["evidence"] == "PARTIAL" for req in result["requirements"]))
            self.assertTrue(
                all(
                    req["label"] == catalog042.REQUIREMENT_LABELS[req["code"]]
                    for req in result["requirements"]
                )
            )
        field, choices, handler, label = gateway.OPERATIONS[PREPARE]
        with patch.dict(
            gateway.OPERATIONS,
            {PREPARE: (field, choices, lambda key: handler(key) | {"debug": MARKER}, label)},
        ):
            response = await self.client.post(
                URL, json=rpc(COMPARE, {"notice_ids": ["21508", "21507"]})
            )
            self.assertEqual(response.json()["result"], gateway._FAILED)
            self.assertNotIn(MARKER, response.text)

    async def test_scoped_proof_is_invalidated_on_revision(self):
        waiting, admitted, changed, partial = map(evidence042.readiness, evidence042.CASES)
        self.assertEqual(waiting["readiness"], "CONDITIONAL")
        self.assertEqual(waiting["eligibility"], "NEEDS_VERIFICATION")
        self.assertEqual(admitted["eligibility"], "ELIGIBLE")
        self.assertEqual(admitted["source_revision"], admitted["proof_revision"])
        self.assertNotEqual(changed["source_revision"], changed["proof_revision"])
        self.assertEqual(changed["department_head_letter"], "requires_reverification")
        self.assertEqual(changed["eligibility"], "NEEDS_VERIFICATION")
        self.assertEqual(partial["evidence"], "LOCAL_MEANING_CORROBORATED")
        self.assertEqual(partial["eligibility"], "NEEDS_VERIFICATION")
        self.assertEqual(partial["missing_attachments"], 1)

    async def test_parallel_workspaces_and_writing_boundaries(self):
        with tempfile.TemporaryDirectory() as parent, patch.object(tempfile, "tempdir", parent):
            untouched = Path(parent) / "private.sqlite3"
            untouched.write_text(MARKER)
            qa, cs = await asyncio.gather(
                *(asyncio.to_thread(evidence042.application, role) for role in evidence042.ROLES)
            )
            self.assertEqual(list(Path(parent).iterdir()), [untouched])
            self.assertEqual(untouched.read_text(), MARKER)
            self.assertNotEqual(qa["draft_sha256"], cs["draft_sha256"])
            self.assertIn("12건", qa["sample_answers"][0]["answer"])
            self.assertIn("9개", cs["sample_answers"][0]["answer"])
            for row in [qa, cs]:
                self.assertEqual(len(row["draft_kinds"]), 4)
                self.assertEqual((row["tone_edit"], row["numeric_edit"]), ("verified", "rejected"))
                self.assertFalse(row["download_available"] or row["applied"])
                for forbidden in (parent, MARKER, "guidance", "token", "private.sqlite3"):
                    self.assertNotIn(forbidden, json_text(row))

    async def test_cleanup_on_failure_and_error_redaction(self):
        with (
            tempfile.TemporaryDirectory() as parent,
            patch.object(tempfile, "tempdir", parent),
            patch.object(evidence042, "_draft_details", side_effect=RuntimeError(MARKER)),
        ):
            result = await self.client.post(URL, json=rpc(COPILOT, {"role": "quality_engineer"}))
            self.assertEqual(list(Path(parent).iterdir()), [])
            self.assertEqual(result.json()["result"], gateway._FAILED)
            self.assertNotIn(MARKER, result.text)

    async def test_no_echo_from_bad_inputs(self):
        for name, (field, choices, _, _) in gateway.OPERATIONS.items():
            for invalid in (
                {},
                {field: MARKER},
                {field: [MARKER]},
                {field: None},
                {field: choices[0], "extra": MARKER},
                {field: choices[0] + "\n"},
            ):
                response = await self.client.post(URL, json=rpc(name, invalid))
                self.assertEqual(response.json()["result"], gateway._FAILED)
                self.assertNotIn(MARKER, response.text)
        for changed in (
            {"method": MARKER},
            {"id": MARKER},
            {"extra": MARKER},
            {"params": {"name": MARKER, "arguments": {}}},
        ):
            response = await self.client.post(
                URL, json=rpc(FIND, {"group": "national_aid"}) | changed
            )
            self.assertNotIn(MARKER, response.text)
            self.assertNotIn("structuredContent", response.text)

    async def test_corrupted_output_and_wrong_binding_blocked(self):
        name = FIND
        field, choices, _, description = gateway.OPERATIONS[name]
        for changed in (
            evidence042.lookup("employment"),
            evidence042.lookup("national_aid") | {"debug": MARKER},
        ):
            with patch.dict(
                gateway.OPERATIONS,
                {name: (field, choices, lambda _, row=changed: row, description)},
            ):
                result = await self.client.post(URL, json=rpc(name, {"group": "national_aid"}))
                self.assertEqual(result.json()["result"], gateway._FAILED)
                self.assertNotIn(MARKER, result.text)

    async def test_transport_limits_and_non_public_endpoints(self):
        for route in ("/mcp/personal", "/docs", "/config", "/../private.sqlite3"):
            self.assertEqual((await self.client.get("http://localhost" + route)).status_code, 404)
        self.assertEqual((await self.client.get(URL)).status_code, 405)
        for payload, code in (
            (b'{"id":1,"id":2}', 400),
            (b'{"x":NaN}', 400),
            (b"{" * 17000, 413),
            (b"\xff", 400),
        ):
            response = await self.client.post(
                URL, content=payload, headers={"content-type": "application/json"}
            )
            self.assertEqual(response.status_code, code)
        origin_response = await self.client.post(
            URL, headers={"origin": "https://example.org"}, json={}
        )
        self.assertEqual(origin_response.status_code, 403)
        for headers in (
            {"content-encoding": "gzip"},
            {"mcp-protocol-version": MARKER},
        ):
            response = await self.client.post(URL, headers=headers, json={})
            self.assertEqual(response.status_code, 400)
        response = await self.client.post(
            URL,
            headers={"authorization": MARKER, "cookie": MARKER},
            json=rpc(FIND, {"group": "national_aid"}),
        )
        self.assertNotIn(MARKER, response.text + repr(response.headers))
        self.assertEqual(response.headers["cache-control"], "no-store")
        self.assertEqual(response.headers["x-content-type-options"], "nosniff")


if __name__ == "__main__":
    unittest.main()
