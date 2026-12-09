"""Extend the approved public seed with checked publisher records."""

from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit

from catalog042 import REQUIREMENT_LABELS, catalog
from contest_output import CATALOG, SOURCE_NAMES
from seed import seed as seed_build5

from chiron.core import Evidence, EvidenceStatus, Health, Record, Scan, Source
from chiron.opportunities import OpportunityStore

PUBLIC_DATA = Path("/opt/chiron/public-data")
DATES = {
    "published_at": "published_at",
    "starts_at": "starts_at",
    "application_deadline": "deadline_at",
    "documents_and_consent_deadline": "documents_deadline_at",
}


def additions():
    records = catalog()
    added = [
        (row, requirements) for row, requirements in records.values()
        if row["official_url"] not in CATALOG
    ]
    if len(records) != 15 or len(added) != 13 or len(CATALOG) != 7:
        raise ValueError("Unexpected checked catalog scope")
    return added


def references():
    records = dict(CATALOG)
    sources = dict(SOURCE_NAMES)
    for row, requirements in additions():
        url = row["official_url"]
        records[url] = {
            "title": row["title"],
            "category": row["category"],
            "eligibility": eligibility_note(requirements),
            "data_origin": "publisher_snapshot",
            "observed_at": row["observed_at"],
            "documents_deadline_at": row["documents_and_consent_deadline"],
            "published_at": row["published_at"],
        }
        sources[row["source_id"]] = (row["publisher"], f"https://{urlsplit(url).hostname}/")
    if len(records) != 20 or len(sources) != 14:
        raise ValueError("Unexpected opportunity or source inventory")
    return records, sources


def eligibility_note(requirements):
    return ", ".join(REQUIREMENT_LABELS[code] for code in requirements) or "공식 공고에서 지원 조건을 확인해야 합니다."


def core_record(row, requirements):
    url = row["official_url"]
    dates = {
        field: Evidence(
            row[name], url, name, "official-contest-snapshot", EvidenceStatus.VERIFIED,
            "date" if len(row[name]) == 10 else "datetime",
        )
        for name, field in DATES.items()
        if row[name] is not None
    }
    fields = {
        **dates,
        "eligibility": Evidence(
            eligibility_note(requirements), url, "지원 조건", "official-contest-snapshot",
            EvidenceStatus(row["eligibility_evidence"]),
        ),
    }
    return Record(row["notice_id"], url, row["title"], (row["category"],), url, evidence=fields)


def seed(data_dir):
    data_dir.parent.mkdir(parents=True, exist_ok=True)
    seed_build5(data_dir)
    _, source_refs = references()
    grouped = defaultdict(list)
    for row, requirements in additions():
        grouped[row["source_id"], row["observed_at"]].append(core_record(row, requirements))
    scans = []
    for (source_id, observed_at), records in sorted(grouped.items()):
        publisher, listing_url = source_refs[source_id]
        source = Source(
            source_id, publisher, "external", listing_url, "official_contest_snapshot",
            official=True, enabled=False,
        )
        scans.append(Scan(
            source, Health.PARTIAL, observed_at, tuple(records), items_seen=len(records),
            details_checked=len(records), mode="live_snapshot",
        ))
    OpportunityStore(data_dir).apply(scans)
    if {entry.name for entry in data_dir.iterdir()} != {"public.sqlite3"}:
        raise ValueError("A public SQLite database is the only permitted data file")


if __name__ == "__main__":
    seed(PUBLIC_DATA)
