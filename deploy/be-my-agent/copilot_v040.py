"""Stateless MCP preparation and writing review for the contest's synthetic applicant."""

from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from typing import Literal

from chiron.adaptive_writing import _review_changes
from chiron.application_copilot import ApplicationCopilot
from chiron.application_documents import KINDS, _compose
from chiron.application_polish import handoff
from chiron.application_workflow import prepare_application
from chiron.career_memory import CareerMemory
from chiron.core import digest, json_text

Scenario = Literal["quality_engineer", "customer_support"]

# Keep the prior draft fingerprint bound to the original fixed guidance hashes.
IM_POET_SOURCE_SHA256 = "7f146a90eccfd1084e498a41c2b1b93e5691e5ef531cc3c7c793b95eee633fe6"
GUIDANCE_SHA256 = "1c609173f90b58e25c66d0e82c7a2cadcf1e58317abade95f552f705df6aaf21"
COPILOT_REVIEW_ACTIONS = ("polish_tone", "alter_number")
_QUESTION_UNITS = {"q1": "characters", "q2": "utf8_bytes"}
_EXPERIENCE_IDS = {
    "결제 API 릴리스 점검": "payment_api_release",
    "장애 재현 자동화": "incident_reproduction",
    "지원 창구 분류": "support_triage",
    "이용 안내문 접근성 점검": "guide_accessibility",
}
_NUMERIC_VARIANTS = {
    "quality_engineer": ("12건", "13건"),
    "customer_support": ("9개", "10개"),
}

_PORTFOLIO = """## 결제 API 릴리스 점검
역할: 서버 품질 확인 담당
기간: 2025년 7월부터 2025년 8월까지
행동: Python으로 결제 API의 회귀 테스트를 작성하였습니다.
개인 성과: 오류 사례 12건을 분류해 회귀 테스트에 추가하였습니다.
팀 성과: 팀은 릴리스 전 API 품질 점검 순서를 합의하였습니다.

## 장애 재현 자동화
역할: 테스트 도구 개발 담당
행동: 서버 로그에서 오류가 발생한 순서를 찾아 테스트 환경에서 재현하였습니다.
개인 성과: 장애 재현 스크립트 3개를 작성하였습니다.

## 지원 창구 분류
역할: 문의 운영 담당
기간: 2025년 9월부터 2025년 10월까지
행동: 고객 문의 원문을 주제별로 분류하고 상담 분류표를 작성하였습니다.
개인 성과: 문의 유형 9개에 접수 기준을 붙였습니다.

## 이용 안내문 접근성 점검
역할: 콘텐츠 편집 담당
행동: 이용자 인터뷰로 안내문의 어려운 표현을 찾아 쉬운 문장으로 교정하였습니다.
팀 성과: 팀은 안내문 시안 3편을 게시하였습니다.
"""
_NOTICES = {
    "quality_engineer": """기업명: 가상온결제연구소
모집 직무: 결제 API 품질 엔지니어
주요 업무: 결제 API 회귀 테스트와 서버 장애 재현
필수 자격: 재학생
우대 조건: Python 경험
채용 절차: 서류 검토 후 면접
지원 마감: 2030-05-01 18:00 KST
제출 서류: 이력서 PDF
자기소개서 문항 1: 결제 API 회귀 테스트를 작성한 경험을 설명해 주세요. (500자 이내)
자기소개서 문항 2: 서버 로그로 장애를 재현한 경험을 설명해 주세요. (UTF-8 1500바이트 이내)
""",
    "customer_support": """기업명: 가상물결서비스
모집 직무: 고객지원 운영 실습생
주요 업무: 고객 문의 분류와 이용 안내문 편집
필수 자격: 재학생
우대 조건: 이용자 인터뷰 경험
채용 절차: 서류 검토 후 면접
지원 마감: 2030-05-01 18:00 KST
제출 서류: 이력서 PDF
자기소개서 문항 1: 고객 문의 유형을 관리하고 상담 분류표를 만든 경험을 설명해 주세요. (500자 이내)
자기소개서 문항 2: 이용자 인터뷰와 안내문 교정에서 맡은 역할을 설명해 주세요. (UTF-8 1500바이트 이내)
""",
}


def _open(folder, scenario):
    # The Core sees no public store, supplied paths or real owner data.
    # No user/profile input enters this private temporary workspace.
    memory = CareerMemory(folder / "workspace")
    owner = memory.create_account(only_if_empty=True)["token"]
    memory.put_profile(owner, {"enrollment": "enrolled"})
    app = ApplicationCopilot(
        SimpleNamespace(data_dir=folder / "workspace", memory=memory, public=None), owner
    )
    path = folder / "synthetic-portfolio.md"
    path.write_text(_PORTFOLIO, encoding="utf-8")
    app.portfolio.import_file(owner, path, kind="portfolio", source_id="contest-synthetic")
    for fact in app.portfolio.inventory(owner)["facts"]:
        app.portfolio.review_fact(
            owner, fact["id"], status="user_confirmed", expected_version=fact["version"]
        )
    app.start(scenario, _NOTICES[scenario], synthetic=True)
    app.analyze(scenario)
    app.select(scenario)
    return app, app.portfolio.inventory(owner)


def _draft_details(app, scenario, inventory):
    state = app.status(scenario)
    documents, answers, _, _, _, issues = _compose(
        state["job"],
        inventory["experiences"],
        state["assignments"],
        state["role_matches"],
        [],
        False,
        inventory["facts"],
    )
    # Use the Core's scoped phrase and length verifier on the same rendered
    # content, including if optional PDF/DOCX rendering is unavailable.
    state["packet"] = {"files": [], "answers": answers}
    writing = handoff(state, inventory, kinds=list(KINDS))
    draft_sha256 = digest(
        json_text(
            [
                scenario,
                IM_POET_SOURCE_SHA256,
                GUIDANCE_SHA256,
                documents,
                writing["question_budgets"],
                [(row["id"], row["text"]) for row in writing["phrases"]],
            ]
        )
    )
    return state, documents, answers, issues, writing, draft_sha256


def _draft(app, scenario, inventory):
    state, documents, _, _, writing, draft_sha256 = _draft_details(app, scenario, inventory)
    return state, sorted(documents), writing, draft_sha256


def _scenario(scenario):
    if not isinstance(scenario, str) or scenario not in _NOTICES:
        raise ValueError("Select a known synthetic scenario")


def _questions(state, inventory, writing):
    approved = {
        experience["id"]: _EXPERIENCE_IDS[experience["title"]]
        for experience in inventory["experiences"]
        if experience["status"] == "user_confirmed" and experience["title"] in _EXPERIENCE_IDS
    }
    assignments = {row["question_id"]: row["experience_id"] for row in state["assignments"]}
    if [row["id"] for row in state["job"]["questions"]] != list(_QUESTION_UNITS):
        raise ValueError("Unexpected synthetic question IDs")
    questions = []
    for question_id, unit in _QUESTION_UNITS.items():
        budget = writing["question_budgets"][question_id]
        current = budget["current"][unit]
        maximum = budget["maximum"][unit]
        if (
            budget["review"]
            or type(current) is not int
            or type(maximum) is not int
            or not 0 < current <= maximum
        ):
            raise ValueError("Unexpected synthetic question length")
        questions.append(
            {
                "id": question_id,
                "experience_id": approved[assignments[question_id]],
                "length": {"unit": unit, "current": current, "maximum": maximum},
            }
        )
    return questions


def _files(prepared, folder):
    records = []
    identities = set()
    for file in prepared["documents"]:
        kind, format_ = file["kind"], file["format"]
        identity = (kind, format_)
        if kind not in KINDS or format_ not in {"docx", "pdf"} or identity in identities:
            raise ValueError("Unexpected synthetic document kind or format")
        identities.add(identity)
        path = Path(file["path"])
        if not path.resolve().is_relative_to(folder.resolve()):
            raise ValueError("The document is outside its temporary workspace")
        data = path.read_bytes()
        fingerprint = sha256(data).hexdigest()
        if not data or fingerprint != file["sha256"] or len(data) != file["size_bytes"]:
            raise ValueError("Generated document checksum or size changed")
        records.append(
            {"kind": kind, "format": format_, "sha256": fingerprint, "size_bytes": len(data)}
        )
    return records


def prepare_application_demo(scenario: Scenario) -> dict:
    """Generate and verify synthetic documents, returning metadata only."""
    _scenario(scenario)
    with TemporaryDirectory(prefix="chiron-contest-application-") as temporary:
        folder = Path(temporary).resolve()
        app, inventory = _open(folder, scenario)
        state, kinds, writing, draft_sha256 = _draft(app, scenario, inventory)
        if kinds != sorted(KINDS):
            raise ValueError("Unexpected synthetic document kinds")
        prepared = prepare_application(app, scenario)
        files = _files(prepared, folder)
        return {
            "scenario": scenario,
            "synthetic": True,
            "draft_sha256": draft_sha256,
            "user_review_required": True,
            "document_kinds": kinds,
            "questions": _questions(state, inventory, writing),
            "files": {
                "status": "generated_ephemerally" if files else "unavailable",
                "download_supported": False,
                "records": files,
            },
        }


def review_demo_writing(scenario: Scenario, draft_sha256: str, action: str) -> dict:
    """Check one fixed synthetic writing variant with the pinned Core."""
    _scenario(scenario)
    if not isinstance(action, str) or action not in COPILOT_REVIEW_ACTIONS:
        raise ValueError("Select a known synthetic writing action")
    with TemporaryDirectory(prefix="chiron-contest-writing-") as temporary:
        app, inventory = _open(Path(temporary).resolve(), scenario)
        _, _, writing, expected = _draft(app, scenario, inventory)
        if draft_sha256 != expected:
            raise ValueError("The writing proposal belongs to a different draft")
        if action == "polish_tone":
            field, original, replacement = "action", "하였습니다", "했습니다"
            disposition = "verified"
        else:
            field = "individual_result"
            original, replacement = _NUMERIC_VARIANTS[scenario]
            disposition = "rejected"
        (phrase,) = (
            row
            for row in writing["phrases"]
            if row["kind"] == "cover_letter"
            and row["question_id"] == "q1"
            and row["field"] == field
        )
        if phrase["text"].count(original) != 1:
            raise ValueError("Unexpected synthetic writing phrase")
        change = {"id": phrase["id"], "text": phrase["text"].replace(original, replacement, 1)}
        proposal = writing["proposal_template"] | {"edits": [change]}
        (reviewed,) = _review_changes(writing, proposal)
        if reviewed["disposition"] != disposition or (
            action == "alter_number" and reviewed["reason"] != "numeric_literal_changed"
        ):
            raise ValueError("Unexpected synthetic writing disposition")
    return {
        "scenario": scenario,
        "synthetic": True,
        "draft_sha256": expected,
        "action": action,
        "question_id": "q1",
        "disposition": reviewed["disposition"],
        "applied": False,
        "user_review_required": True,
    }
