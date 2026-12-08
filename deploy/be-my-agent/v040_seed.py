"""Add the contest-only v0.4.0 public snapshots to the frozen build.6 seed."""

import json
from hashlib import sha256
from pathlib import Path

from seed import seed as seed_build6

from chiron.core import Evidence, EvidenceStatus, Health, Record, Scan, Source
from chiron.service import Chiron

_SNAPSHOT_SHA256 = "2c3002f3788a66ea7eb6a4446ed5968000df298e7b9c76315f220ba2c3fc5bd2"
_snapshot_bytes = Path(__file__).with_name("v040-notices.json").read_bytes()
if sha256(_snapshot_bytes).hexdigest() != _SNAPSHOT_SHA256:
    raise ValueError("Contest snapshot has not been reviewed")
_CATALOG = json.loads(_snapshot_bytes)
if _CATALOG["schema_version"] != 1:
    raise ValueError("Unexpected public snapshot schema")

OBSERVED_AT = _CATALOG["observed_at"]
SNAPSHOT_FACTS = {
    row["official_url"]: {**row, "data_origin": "publisher_snapshot", "observed_at": OBSERVED_AT}
    for source in _CATALOG["sources"]
    for row in source["records"]
}
SNAPSHOT_SOURCE_IDS = {
    row["official_url"]: source["id"] for source in _CATALOG["sources"] for row in source["records"]
}
SNAPSHOT_SOURCE_NAMES = {
    source["id"]: (source["name"], source["listing_url"]) for source in _CATALOG["sources"]
}
SOURCE_WINDOW = "공식 상세를 대조한 2026-12-05 표본"

_DATE_LOCATORS = {"published_at": "게시일", "starts_at": "접수 기간", "deadline_at": "접수 기간"}
_METHOD = "official-date-and-link-snapshot"


def _record(row):
    url = row["official_url"]
    eligibility_status = EvidenceStatus(row["verification"]["eligibility_status"])
    if eligibility_status not in {EvidenceStatus.PARTIAL, EvidenceStatus.UNVERIFIED}:
        raise ValueError("Public snapshot cannot certify eligibility")
    evidence = {
        "title": Evidence(row["title"], url, "공지 제목", _METHOD, EvidenceStatus.VERIFIED),
        "eligibility": Evidence(
            row["eligibility"], url, "공식 상세에서 확인한 지원 조건", _METHOD, eligibility_status
        ),
    }
    for field, locator in _DATE_LOCATORS.items():
        value = row[field]
        if value is not None:
            evidence[field] = Evidence(
                value,
                url,
                locator,
                _METHOD,
                EvidenceStatus.VERIFIED,
                "datetime" if "T" in value else "date",
            )
    return Record(row["key"], url, row["title"], (row["category"],), url, evidence=evidence)


def seed_additional(chiron):
    """Write reviewed public rows with incomplete requirements."""
    scans = []
    record_ids = set()
    for entry in _CATALOG["sources"]:
        name, listing_url = SNAPSHOT_SOURCE_NAMES[entry["id"]]
        source = Source(
            entry["id"], name, "external", listing_url, "official_web_reader", official=True
        )
        records = tuple(_record(row) for row in entry["records"])
        if any(
            record.official_url is None or not source.owns(record.official_url)
            for record in records
        ):
            raise ValueError("Snapshot detail and source must share their official host")
        record_ids.update(record.key for record in records)
        scans.append(
            Scan(
                source,
                Health.PARTIAL,
                OBSERVED_AT,
                records,
                window=SOURCE_WINDOW,
                items_seen=len(records),
                details_checked=len(records),
                warnings=("접수 여부와 추가 요건은 공식 원문에서 다시 확인하세요.",),
                mode="live_snapshot",
            )
        )
    if len(record_ids) != sum(len(scan.records) for scan in scans):
        raise ValueError("Duplicate official snapshot record")
    chiron.public.apply(scans)
    return record_ids


def seed(data: Path):
    seed_build6(data)
    service = Chiron(data)
    seed_additional(service)
    if {path.name for path in data.iterdir()} != {"public.sqlite3"}:
        raise RuntimeError("Contest seeding must create only the public database")


if __name__ == "__main__":
    seed(Path("/opt/chiron/public-data"))
