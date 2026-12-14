"""Pinned, bounded public projection for the reviewed competition catalog."""

import hashlib
import json
import sqlite3
from contextlib import closing
from itertools import permutations
from pathlib import Path

CATEGORIES = ("scholarship", "internship", "employment", "competition", "extracurricular")
NOTICE_IDS = (
    "21507",
    "21508",
    "142523",
    "232656694",
    "5843608003",
    "307583",
    "307829",
    "7914",
    "smartcity-ai-2026",
    "21530",
    "duru-186034",
    "307616",
    "mabik-2027-01",
    "22012966",
    "bor-1264",
)
APPROVED_CATALOG_SHA256 = "473a0157f1ac69fb3238d85aca6b9c287b714ff5593794172b04193d35e4acd5"
_SNAPSHOT = {
    "source_mode": "saved_snapshot",
    "checked_live_for_this_request": False,
}
_COMPARISONS = {
    "FIRST_EARLIER",
    "SECOND_EARLIER",
    "SAME_TIMESTAMP",
    "SAME_DAY_TIME_UNVERIFIED",
}
_REFERENCE_KEYS = ("title", "publisher", "source_id", "official_url")
_SUMMARY_KEYS = (
    "notice_id",
    "category",
    "application_deadline",
    "deadline_precision",
    "documents_and_consent_deadline",
    "observed_at",
    "snapshot_revision",
)


def _text(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _summary(record):
    return (
        _SNAPSHOT
        | {field: record[field] for field in _SUMMARY_KEYS}
        | {
            "publisher_reference": {field: record[field] for field in _REFERENCE_KEYS},
        }
    )


def _date_evidence(record, fields):
    return {
        field: {
            "value": record[field],
            "status": "RECORDED" if record[field] is not None else "UNVERIFIED",
        }
        for field in fields
    }


class PublicSnapshot:
    def __init__(self, data_dir: Path):
        uri = (data_dir / "public.sqlite3").resolve().as_uri() + "?mode=ro&immutable=1"
        with closing(sqlite3.connect(uri, uri=True)) as db:
            db.execute("PRAGMA query_only=ON")
            notices = db.execute("SELECT id, projection FROM notices ORDER BY id").fetchall()
            comparisons = db.execute(
                "SELECT first_id, second_id, result FROM comparisons ORDER BY first_id, second_id"
            ).fetchall()
        observed_digest = hashlib.sha256(_text([notices, comparisons]).encode()).hexdigest()
        if observed_digest != APPROVED_CATALOG_SHA256:
            raise ValueError("Public snapshot does not match the reviewed release")
        self.records = {key: json.loads(row) for key, row in notices}
        self.comparison = {(first, second): result for first, second, result in comparisons}
        if (
            set(self.records) != set(NOTICE_IDS)
            or {record["category"] for record in self.records.values()} != set(CATEGORIES)
            or set(self.comparison) != set(permutations(NOTICE_IDS, 2))
            or not set(self.comparison.values()) <= _COMPARISONS
        ):
            raise ValueError("Public snapshot scope is inconsistent")

    def search(self, category):
        matching = [
            record
            for record in self.records.values()
            if category == "all" or record["category"] == category
        ]
        matching.sort(key=lambda row: (row["application_deadline"][:10], row["notice_id"]))
        return _SNAPSHOT | {
            "category": category,
            "ordering": "APPLICATION_DATE_KST",
            "notice_count": len(matching),
            "items": [_summary(record) for record in matching],
        }

    def evidence(self, notice_id):
        record = self.records[notice_id]
        notice = _summary(record) | {
            field: record[field] for field in ("published_at", "starts_at", "window_at_observation")
        }
        fields = _date_evidence(
            record,
            ("published_at", "starts_at", "application_deadline", "documents_and_consent_deadline"),
        )
        return _SNAPSHOT | {
            "notice": notice,
            "field_evidence": fields
            | {
                "eligibility": {"status": record["eligibility_evidence"]},
                "attachments": {"status": record["attachments"]},
            },
            "requirements": [item | {"status": "PARTIAL"} for item in record["requirements"]],
            "eligibility": "NEEDS_VERIFICATION",
        }

    def compare(self, notice_ids):
        return _SNAPSHOT | {
            "items": [_summary(self.records[key]) for key in notice_ids],
            "comparison": self.comparison[tuple(notice_ids)],
        }

    def coverage(self):
        categories = dict.fromkeys(CATEGORIES, 0)
        sources = {}
        for record in self.records.values():
            categories[record["category"]] += 1
            source_id = record["source_id"]
            source = sources.setdefault(
                source_id,
                {
                    "source_id": source_id,
                    "publisher": record["publisher"],
                    "observed_at": record["observed_at"],
                    "notice_count": 0,
                },
            )
            source["observed_at"] = max(source["observed_at"], record["observed_at"])
            source["notice_count"] += 1
        return _SNAPSHOT | {
            "notice_count": len(self.records),
            "categories": categories,
            "sources": sorted(sources.values(), key=lambda item: item["source_id"]),
        }
