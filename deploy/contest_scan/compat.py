"""Read-only competition profile for the shared CHIRON FastMCP server."""

import json
import logging
from pathlib import Path

from contracts_compat import (
    PUBLIC_OUTPUTS,
    PUBLIC_TOOL_CONTRACTS,
    READ_ONLY_ANNOTATIONS,
    CategoryFilter,
    Comparison,
    Coverage,
    Evidence,
    NoticeID,
    NoticePair,
    Search,
    schema_contract,
)
from managed_compat import ManagedIngress
from provenance_compat import (
    DATE_QUALIFICATIONS,
    DIRECT_DATE_METHOD,
    OBSERVATION_SCOPE,
    PUBLISHER_REVISIONS,
)
from pydantic import ValidationError
from snapshot import NOTICE_IDS, PublicSnapshot

from chiron.core import EvidenceStatus, canonical_url, digest, json_text, timestamp
from chiron.integrations.remote_mcp import create_app as create_core_app
from chiron.integrations.remote_settings import RemoteSettings
from chiron.opportunities import OpportunityStore

VERSION = "0.4.2-compat.2"
PUBLIC_DATA = Path("/opt/chiron/public-data")
_PUBLIC_ERROR = {"code": "PUBLIC_RESULT_UNAVAILABLE"}
_OBSERVATION = {"observation_scope": OBSERVATION_SCOPE}
_FIELDS = {
    "published_at": "published_at",
    "starts_at": "starts_at",
    "application_deadline": "deadline_at",
    "documents_and_consent_deadline": "documents_deadline_at",
}


class CoreCatalog:
    def __init__(self, root):
        self._root = root

    def snapshot(self):
        return PublicSnapshot(self._root)

    def ready(self):
        catalog = self.snapshot().search("all")["items"]
        rows = OpportunityStore(self._root, read_only=True).search(
            limit=len(NOTICE_IDS),
            include_coverage=False,
        )
        _check_search(rows, catalog)
        return True

    def profile(self, chiron):
        def search_opportunities(category: CategoryFilter) -> Search:
            """분야별로 저장된 공식 공고와 신청 마감을 조회합니다."""
            snapshot = self.snapshot()
            result = snapshot.search(category)
            rows = chiron.public.search(
                category="" if category == "all" else category,
                limit=len(NOTICE_IDS),
                include_coverage=False,
            )
            items = _check_search(rows, result["items"])
            return result | _OBSERVATION | {"notice_count": len(items), "items": items}

        def get_opportunity_evidence(notice_id: NoticeID) -> Evidence:
            """공고별 원문, 관측 시각, 일정, 확인이 필요한 지원 조건을 조회합니다."""
            output = self.snapshot().evidence(notice_id)
            item = output["notice"]
            field_evidence = output["field_evidence"].copy()
            for field in _FIELDS:
                qualification = DATE_QUALIFICATIONS.get((notice_id, field))
                if qualification:
                    field_evidence[field] = field_evidence[field] | {"status": qualification.status}
            return (
                output
                | _OBSERVATION
                | {
                    "notice": _check_core(chiron.public.get(_key(item)), item),
                    "field_evidence": field_evidence,
                }
            )

        def compare_opportunity_deadlines(notice_ids: NoticePair) -> Comparison:
            """서로 다른 두 공고의 신청 마감을 비교하고 별도 서류 마감도 확인합니다."""
            result = self.snapshot().compare(notice_ids)
            items = [_check_core(chiron.public.get(_key(item)), item) for item in result["items"]]
            return result | _OBSERVATION | {"items": items}

        def get_coverage() -> Coverage:
            """저장된 공고 수, 분야별 건수와 출처별 관측 범위를 조회합니다."""
            result = self.snapshot().coverage()
            stored = chiron.public.coverage()
            observed = {
                (source["id"], source["name"], source["observed_at"])
                for source in stored["sources"]
                if source["mode"] == "live_snapshot"
            }
            expected = {
                (source["source_id"], source["publisher"], timestamp(source["observed_at"]))
                for source in result["sources"]
            }
            if stored["publisher_observations"] != result["notice_count"] or observed != expected:
                raise ValueError("Unexpected public coverage")
            return result | _OBSERVATION | {"notice_count": stored["publisher_observations"]}

        return VERSION, (
            search_opportunities,
            get_opportunity_evidence,
            compare_opportunity_deadlines,
            get_coverage,
        )


def _key(item):
    return digest(canonical_url(item["publisher_reference"]["official_url"]))[:32]


def _check_search(rows, catalog):
    index = {_key(item): item for item in catalog}
    if set(index) != {row["id"] for row in rows["items"]} or rows["next_offset"] is not None:
        raise ValueError("Unexpected public search scope")
    items = [_check_core(row, index[row["id"]]) for row in rows["items"]]
    return sorted(items, key=lambda row: (row["application_deadline"][:10], row["notice_id"]))


def _check_core(row, item):
    reference = item["publisher_reference"]
    if (
        row["title"] != reference["title"]
        or row["official_url"] != reference["official_url"]
        or row["source_ids"] != [reference["source_id"]]
        or row["categories"] != [item["category"]]
        or row["last_observed_at"] != timestamp(item["observed_at"])
        or row["modes"] != ["live_snapshot"]
    ):
        raise ValueError("Unexpected public observation")
    fields = row["evidence"]
    notes = []
    notice_id = item["notice_id"]
    for public_name, core_name in _FIELDS.items():
        if public_name not in item:
            continue
        value = item[public_name]
        field = fields.get(core_name, {})
        qualification = DATE_QUALIFICATIONS.get((notice_id, public_name))
        status = EvidenceStatus.PARTIAL if qualification else EvidenceStatus.VERIFIED
        method = qualification.method if qualification else DIRECT_DATE_METHOD
        if field.get("value") != value or (
            value is not None
            and (
                field.get("status") != status
                or field.get("method") != method
                or field.get("url") != reference["official_url"]
                or field.get("precision") != ("date" if len(value) == 10 else "datetime")
            )
        ):
            raise ValueError("Unexpected public field evidence")
        if qualification:
            notes.extend(
                {"field": public_name, "code": code, "supporting_url": link}
                for code, link in qualification.notes
            )
    return (
        item
        | _OBSERVATION
        | {
            "category": row["categories"][0],
            "application_deadline": fields["deadline_at"]["value"],
            "documents_and_consent_deadline": fields.get("documents_deadline_at", {}).get("value"),
            "publisher_revision": PUBLISHER_REVISIONS.get(notice_id),
            "evidence_notes": notes,
            "publisher_reference": reference
            | {
                "title": row["title"],
                "official_url": row["official_url"],
                "source_id": row["source_ids"][0],
            },
        }
    )


def _envelope(response, data, *, failed=False):
    return {
        "jsonrpc": "2.0",
        "id": response.get("id"),
        "result": {
            "structuredContent": data,
            "isError": failed,
            "content": [
                {
                    "type": "text",
                    "text": json.dumps(data, ensure_ascii=False, separators=(",", ":")),
                }
            ],
        },
    }


def _protocol_error(response, code):
    return {
        "jsonrpc": "2.0",
        "id": response.get("id"),
        "error": {"code": code, "message": "Request unavailable."},
    }


def _project_tools(response):
    try:
        result = response["result"]
        tools = result["tools"]
        if not isinstance(tools, list) or result.get("nextCursor") is not None:
            raise ValueError("Incomplete public tool inventory")
        registered = {tool["name"]: tool for tool in tools}
        if len(registered) != len(tools) or registered.keys() != PUBLIC_TOOL_CONTRACTS.keys():
            raise ValueError("Unexpected public tool inventory")
        for name, contract in PUBLIC_TOOL_CONTRACTS.items():
            tool = registered[name]
            if tool.get("execution") not in (None, {"taskSupport": "forbidden"}):
                raise ValueError("Unexpected tool execution capability")
            hints = tool["annotations"]
            if any(hints.get(key) is not value for key, value in READ_ONLY_ANNOTATIONS.items()):
                raise ValueError("Unexpected tool permissions")
            for key in ("inputSchema", "outputSchema"):
                if json_text(schema_contract(tool[key])) != json_text(contract[key]):
                    raise ValueError("Unexpected tool schema")
    except (AttributeError, KeyError, TypeError, ValueError, RecursionError):
        return _protocol_error(response, -32603)
    return {
        "jsonrpc": "2.0",
        "id": response.get("id"),
        "result": {"tools": list(PUBLIC_TOOL_CONTRACTS.values())},
    }


def project(request, response):
    """Keep standard MCP results and strip internal validation and tool error text."""
    if "error" in response:
        return _protocol_error(response, response["error"]["code"])
    if not isinstance(request, dict):
        return response
    if request.get("method") == "tools/list":
        return _project_tools(response)
    if request.get("method") != "tools/call":
        return response
    params = request.get("params")
    result = response.get("result", {})
    data = result.get("structuredContent")
    name = params.get("name") if isinstance(params, dict) else None
    if isinstance(name, str) and name in PUBLIC_OUTPUTS and not result.get("isError"):
        try:
            return _envelope(response, PUBLIC_OUTPUTS[name].validate_python(data))
        except ValidationError:
            pass
    return _envelope(response, _PUBLIC_ERROR, failed=True)


def create_app(data_dir: Path):
    catalog = CoreCatalog(data_dir)
    return ManagedIngress(
        create_core_app(
            data_dir,
            RemoteSettings(max_request_bytes=16_384, max_response_bytes=65_536),
            readiness=catalog.ready,
            public_profile=catalog.profile,
        ),
        project,
    )


if __name__ == "__main__":
    import uvicorn

    # SDK diagnostics can contain caller-supplied fields.
    sdk_logger = logging.getLogger("mcp")
    sdk_logger.handlers[:] = [logging.NullHandler()]
    sdk_logger.propagate = False
    uvicorn.run(
        create_app(PUBLIC_DATA),
        host="0.0.0.0",
        port=8000,
        lifespan="on",
        proxy_headers=False,
        access_log=False,
        server_header=False,
        ws="none",
        log_level="warning",
    )
