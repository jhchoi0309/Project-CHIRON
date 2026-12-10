# v5.1 재현 방법

유형=Claude 산출물, 원본 출처=Claude 프로젝트

## 요약

- v5.1은 **모델 2회 독립 추출 → 3단계 검토 1회 → 코드 판정** 순서로 돌아갑니다. 모델은 조건을 고정 항목표(`fields.py`)에 연결만 하고, 판정은 코드(`judge.py`, `predict.py`, `stage3.py`)가 합니다.
- 고정본 확인: `python verify_freeze.py` (저장소 사본이 eval-v8 채점 때 고정한 코드와 같은지 해시로 확인).
- 한 공고 × 한 학생 판정: `python decide_cli.py --notice ... --runs A.json B.json [--review R.json] --student ...`.
- 지어낸 예시로 바로 실행해 볼 수 있습니다: `example/` (실제 공고·학생 아님), 테스트 `tests/test_scholarship_skeleton_v51.py`.
- **평가 정답·평가용 학생·모델 응답 원본은 저장소에 없습니다.** 해시(`FREEZE-v51-gold-fin8.sha256`, `ev8-responses.sha256`, `ev8-reviews.sha256`)만 있고 원본은 해담님 프로젝트 파일에 보관합니다. 따라서 eval-v8 점수는 이 저장소만으로 다시 계산할 수 없고, 다시 계산해서도 안 됩니다(최종 세트 1회 채점 원칙).

## 1. 파일

| 파일 | 역할 |
| --- | --- |
| `prompt-v7.md` | 1단(모델) 추출 프롬프트. 조건 → 항목표 연결, `about:"applicant"`, 모르면 `[본인확인]` |
| `review-prompt-v51.md` | 3단계 검토 프롬프트(두 추출의 차이·보류 표지 질문에 답하고 조정 트리 작성) |
| `fields.py` | 고정 학생 항목표: `PROFILE`(직접 비교 항목), `FACTS`(가입 때 한 번 답하는 예/아니오 항목과 질문 문구) |
| `judge.py` | 2단(코드) 3값 판정(충족/불충족/모름)과 학생에게 물을 항목(`open_items`) |
| `predict.py` | 인용 원문 대조(`chiron.full_document_review.verify_leaf`), 한 실행 판정(`decide_run`) |
| `stage3.py` | 두 실행 + 검토 결합 판정(`decide3`, `R_VOTE="no_inel"`, `STRICT_RESTRICTING=False`) |
| `catalog.py` | v4 계열 표준 항목 목록(판정기 호환용) |
| `decide_cli.py` | 판정 실행기(위 함수들을 묶은 얇은 CLI) |
| `verify_freeze.py` | 고정본 해시 확인 |
| `build_rev51.py`, `build_rev8.py` | 검토 작업 파일 생성(개발/검증 세트용, eval-v8용) |
| `load_ev8.py`, `eval8_score.py` | eval-v8 적재·1회 채점 기록(비공개 데이터 경로는 환경 변수) |
| `README.md` | v5.1 결과 보고(eval-v8) |

의존: 저장소의 `src/chiron/full_document_review.py`(인용 검증·표지 탐지). 테스트와 CLI는 `src`가 import 경로에 있어야 합니다(`PYTHONPATH=src` 또는 pytest 설정).

## 2. 실행 순서

1. **공고 준비**: 공고마다 `{"title", "body", "posted"}`. 본문은 게시판 원문 그대로(요약·정리 금지). 첨부에 자격이 있으면 첨부 원문을 본문 뒤에 붙입니다.
2. **추출 2회(A, B)**: 정답을 볼 수 없는 작업자(별도 Claude 세션)에게 `prompt-v7.md`와 공고 하나씩을 주고 `{"rule": ...}` JSON을 받습니다. A와 B는 서로의 결과·작업 폴더를 보지 못하게 분리합니다. 우리 실험에서는 공고 1건당 `tasks/notice-N.txt`(NOTICE_ID, POSTED_ON, TITLE, BODY) → `out/response-N.json` 형식을 썼습니다.
3. **검토 1회**: `stage3.questions()`가 두 추출에서 남은 보류 질문을 만들고, `build_rev*.py`가 `tasks/review-N.txt`(TREE_A, TREE_B, QUESTIONS, BODY)를 씁니다. 작업자는 `review-prompt-v51.md`로 `out/review-N.json`을 냅니다.
4. **판정**: `stage3.decide3([A, B], review, body, title, posted, student)` 또는 `decide_cli.py`. 결과는 ELIGIBLE / CONDITIONAL(남은 것이 학생 본인 확인뿐) / INELIGIBLE / NEEDS_VERIFICATION.
5. **학생 질문**: CONDITIONAL·보류일 때 `ask_first`(판정기 `open_items` + 미응답 `FACTS` 질문)를 먼저 묻고, 답을 받은 뒤 다시 판정합니다.

유료 API는 쓰지 않았습니다. 엔진에 모델 호출을 붙일 때도 위 1~3의 입출력 형식을 그대로 쓰면 됩니다.

## 3. 평가 절차(과적합 방지)

- 세트는 대학 단위로 **개발(dev) / 중간검증(val) / 최종(fin)** 으로 나눕니다. 수정은 dev에서만, val은 확인용, fin은 코드 고정 후 **1회만** 채점합니다.
- 정답 매핑과 학생은 모델 응답보다 먼저 쓰고 해시로 고정합니다(`FREEZE-v51-gold-fin8.sha256`). 그다음 코드를 고정합니다(`FREEZE-v51.sha256`). `eval8_score.py`는 두 해시가 맞지 않거나 이미 채점했으면 실행을 거부합니다.
- 재채점용 환경 변수: `SCHOLARSHIP_WORK`(추출·검토 응답 폴더), `SCHOLARSHIP_PRIVATE`(비공개 정답 원본 루트). 이미 채점한 eval-v1~v8은 다시 쓰지 않습니다. 새 버전은 새 세트를 수집해 같은 절차를 밟아야 합니다.

## 4. 한계(정직하게)

- v5.1 개발·검증 세트(dev 279/306, val 263/279)의 **추출 응답 원본은 임시 작업 폴더에 있어 보존되지 않았습니다.** 그 점수를 재현하려면 2절 2~3단계를 다시 실행해야 하고, 모델 실행마다 결과가 조금씩 달라질 수 있습니다.
- 추출·검토 작업자에게 준 짧은 실행 지시문(`extract-brief.txt`, `review-brief.txt`)도 같은 이유로 보존되지 않았습니다. 해시는 `FREEZE-v51.sha256`에 남아 있고, 요지는 2절과 같습니다(프롬프트 파일을 읽고, 공고 하나당 JSON 하나, 정답·다른 작업자 폴더 열람 금지).
- 저장소로 옮기며 `predict.py` 11행, `build_rev51.py` 4행의 경로 줄만 바꿨습니다. `verify_freeze.py`가 이 두 줄을 되돌려 고정 해시와 일치함을 확인합니다.
