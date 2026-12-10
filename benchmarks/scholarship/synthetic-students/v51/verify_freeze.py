"""저장소 사본이 고정본(FREEZE-v51.sha256)과 같은 코드인지 확인한다.

저장소로 옮기며 바꾼 것은 경로 줄 2개뿐이다(predict.py 11행, build_rev51.py 4행).
그 줄을 고정 당시 값으로 되돌려 해시를 비교한다. 해시 목록의 브리프 2개(extract/review-brief.txt)는
작업자에게 준 짧은 실행 지시문으로, 임시 작업 폴더에 있어 보존되지 않았다(요지는 REPRODUCE.md 2절).
"""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
FROZEN_LINES = {
    "predict.py": (11, 'sys.path.insert(0, "/home/user/chiron-00b/src")'),
    "build_rev51.py": (4, "S='/tmp/claude-0/-home-user/aa77a415-88f4-5447-9944-72ee2ba1170f/scratchpad/'"),
}
MAP = {"v51/rev/prompt.md": HERE / "review-prompt-v51.md", "v51/prompt-v7.md": HERE / "prompt-v7.md",
       "/home/user/chiron-00b/src/chiron/full_document_review.py": REPO / "src/chiron/full_document_review.py"}


def digest(path):
    lines = path.read_text(encoding="utf-8").split("\n")
    if path.name in FROZEN_LINES and path.parent == HERE:
        n, text = FROZEN_LINES[path.name]
        lines[n - 1] = text
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


def main():
    bad = 0
    for row in (HERE / "FREEZE-v51.sha256").read_text().splitlines():
        want, name = row.split(maxsplit=1)
        path = MAP.get(name) or (HERE / name.split("/", 1)[1] if name.startswith("syn/") else None)
        if path is None or not path.exists():
            print("SKIP", name, "(저장소에 없음)")
            continue
        ok = digest(path) == want
        bad += not ok
        print("OK  " if ok else "DIFF", name)
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main()
