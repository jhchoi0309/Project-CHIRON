"""Build the scanner's immutable public snapshot from the reviewed contest catalog."""

import json
import sqlite3
from contextlib import closing
from itertools import permutations
from pathlib import Path

from catalog042 import REQUIREMENT_LABELS, catalog, compare


def rows_for_snapshot():
    records = catalog()
    notices = []
    comparisons = []
    for key, (record, requirements) in sorted(records.items()):
        notice = record | {
            "requirements": [
                {"code": code, "label": REQUIREMENT_LABELS[code]} for code in requirements
            ]
        }
        notices.append((key, json.dumps(notice, ensure_ascii=False, sort_keys=True)))
    for first, second in permutations(sorted(records), 2):
        # The finished contest candidate already checks precision and day ordering.
        # Its comparison only needs the four reference fields for serialization.
        public = []
        for key in (first, second):
            record = records[key][0]
            reference = {
                field: record[field]
                for field in ("title", "publisher", "source_id", "official_url")
            }
            public.append({"notice": record | {"publisher_reference": reference}})
        comparisons.append((first, second, compare(*public)["comparison"]))
    return notices, comparisons


def seed(data_dir: Path) -> None:
    data_dir.mkdir(parents=True, exist_ok=True)
    target = data_dir / "public.sqlite3"
    if target.exists():
        raise FileExistsError(target)
    write_projection(target)


def write_projection(target: Path) -> None:
    """Add the fixed projection to a new snapshot or the public Core database."""
    notices, comparisons = rows_for_snapshot()
    with closing(sqlite3.connect(target)) as db, db:
        db.execute("CREATE TABLE notices (id TEXT PRIMARY KEY, projection TEXT NOT NULL)")
        db.execute(
            "CREATE TABLE comparisons (first_id TEXT NOT NULL, second_id TEXT NOT NULL, "
            "result TEXT NOT NULL, PRIMARY KEY (first_id, second_id))"
        )
        db.executemany("INSERT INTO notices VALUES (?, ?)", notices)
        db.executemany("INSERT INTO comparisons VALUES (?, ?, ?)", comparisons)


if __name__ == "__main__":
    seed(Path("/opt/chiron/public-data"))
