"""v5.1 3단 뼈대 판정기: 지어낸 예시 공고 1건 × 학생 3명(benchmarks/.../v51/example)."""
import copy, json, sys
from pathlib import Path

V51 = Path(__file__).resolve().parents[1] / "benchmarks/scholarship/synthetic-students/v51"
sys.path.insert(0, str(V51))

import decide_cli  # noqa: E402


def _run(tmp_path, change=None):
    student = json.loads((V51 / "example/student.json").read_text(encoding="utf-8"))
    if change:
        change(student)
    p = tmp_path / "student.json"
    p.write_text(json.dumps(student, ensure_ascii=False), encoding="utf-8")
    ex = V51 / "example"
    return decide_cli.main(["--notice", str(ex / "notice.json"), "--runs",
                            str(ex / "response-A.json"), str(ex / "response-B.json"), "--student", str(p)])


def test_eligible_student(tmp_path):
    assert _run(tmp_path)["label"] == "ELIGIBLE"


def test_low_gpa_is_ineligible(tmp_path):
    assert _run(tmp_path, lambda s: s["gpa"].update(previous_term="2.5"))["label"] == "INELIGIBLE"


def test_unanswered_fact_is_asked_not_guessed(tmp_path):
    def drop(s):
        s["checks"].pop("near_poor"); s["checks"].pop("basic_livelihood")
    out = _run(tmp_path, drop)
    assert out["label"] == "NEEDS_VERIFICATION"
    assert "차상위계층입니까?" in out["ask_first"]
