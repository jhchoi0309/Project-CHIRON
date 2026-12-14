"""Build the scoped Core database and checked competition projection offline."""

import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit

from catalog042 import catalog
from provenance_compat import DATE_QUALIFICATIONS, DIRECT_DATE_METHOD
from seed_scanner import write_projection

from chiron.core import Evidence, EvidenceStatus, Health, Record, Scan, Source
from chiron.opportunities import OpportunityStore

DATES = {
    "published_at": "published_at",
    "starts_at": "starts_at",
    "application_deadline": "deadline_at",
    "documents_and_consent_deadline": "documents_deadline_at",
}


def core_record(row):
    url = row["official_url"]
    dates = {}
    for name, field in DATES.items():
        value = row[name]
        if value is None:
            continue
        qualification = DATE_QUALIFICATIONS.get((row["notice_id"], name))
        dates[field] = Evidence(
            value,
            url,
            name,
            qualification.method if qualification else DIRECT_DATE_METHOD,
            EvidenceStatus.PARTIAL if qualification else EvidenceStatus.VERIFIED,
            "date" if len(value) == 10 else "datetime",
        )
    return Record(row["notice_id"], url, row["title"], (row["category"],), url, evidence=dates)


def seed(data_dir: Path):
    data_dir.mkdir(parents=True, exist_ok=False)
    sources = {}
    grouped = defaultdict(list)
    for row, _ in catalog().values():
        source_id = row["source_id"]
        if source_id not in sources:
            host = urlsplit(row["official_url"]).hostname
            sources[source_id] = Source(
                source_id,
                row["publisher"],
                "external",
                f"https://{host}/",
                "official_contest_snapshot",
                official=True,
                enabled=False,
            )
        grouped[source_id, row["observed_at"]].append(core_record(row))
    store = OpportunityStore(data_dir)
    store.apply(
        [
            Scan(
                sources[source_id],
                Health.PARTIAL,
                observed_at,
                tuple(records),
                items_seen=len(records),
                details_checked=len(records),
                mode="live_snapshot",
            )
            for (source_id, observed_at), records in sorted(grouped.items())
        ]
    )
    write_projection(data_dir / "public.sqlite3")
    if {child.name for child in data_dir.iterdir()} != {"public.sqlite3"}:
        raise RuntimeError("Expected one public database only")


if __name__ == "__main__":
    seed(Path(sys.argv[1]) if len(sys.argv) == 2 else Path("/opt/chiron/public-data"))
