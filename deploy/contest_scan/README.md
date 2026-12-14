# 공모전 공고 스캐너와 호환판

[스캐너](scanner.py)와 [FastMCP 호환판](compat.py)은 2026년 12월 4일부터 9일까지 확인한 [공식 공고 저장본](../contest042/catalog042.py)을 조회합니다. 출처 13곳의 공고 15건 중 장학이 4건, 인턴이 4건, 채용이 2건, 공모전이 3건, 대외활동이 2건입니다. 두 후보 모두 개인 프로필 없이 동작하며 실시간 조회 여부를 `checked_live_for_this_request: false`로 표시합니다.

| 도구 | 입력 | 확인할 내용 |
| --- | --- | --- |
| `search_opportunities` | 분야 하나 또는 전체 | 공식 출처, 신청 마감, 증빙 마감과 저장 시각 |
| `get_opportunity_evidence` | 공고 ID 하나 | 일정별 근거와 첨부 확인 범위, 지원 전에 확인할 조건 |
| `compare_opportunity_deadlines` | 서로 다른 공고 ID 두 개 | 신청 마감 순서와 별도 서류 마감. 날짜가 같고 시각을 모르면 선후를 유보합니다. |
| `get_coverage` | 없음 | 전체 건수, 분야별 건수, 출처별 관측 범위 |

호환판은 [공개 도구 계약](contracts_compat.py)에 맞춰 목록과 응답을 검사합니다. [날짜 근거](provenance_compat.py)는 당근 인턴의 예정 마감 연도를 다른 출처에서 확인한 경우와 성균관대 장학 공고의 시작일과 요일이 다른 경우를 구분합니다. `observed_at`은 해당 공고를 포함한 묶음의 저장 기준 시각입니다. 게시자가 수정한 날과 다시 확인한 날은 `publisher_revision`에서 확인하세요.

## 통합 소스 시험

저장소 루트에서 개발용 의존성을 설치한 환경으로 실행하세요. 임시 SQLite에 저장한 공고 15건과 마감 순서쌍 210개, 공개 도구 계약과 조회 전후 데이터 일치 여부를 확인합니다.

```sh
PYTHONPATH=src python -m unittest -v tests.test_contest_scanner tests.test_contest_compat
```

## 공모전 후보별 이미지 재현

각 이미지에는 해당 커밋 루트에 있는 `Dockerfile`과 빌드 제외 규칙이 필요합니다. 현재 `main`의 루트 이미지는 별도로 관리합니다. 당시 빌드를 재현할 때는 아래에서 한 커밋을 골라 전체 트리를 별도 디렉터리에 펼치세요.

| 판본 | 원본 커밋 |
| --- | --- |
| 스캐너 2차 | [42aa758](https://github.com/jhchoi0309/Project-CHIRON/commit/42aa7582a8872e36b958ea8b5da74006abc715ab) |
| 호환판의 공개 도구 검사 | [db6f458](https://github.com/jhchoi0309/Project-CHIRON/commit/db6f4589c94a4fd89ab29e02e9f3aa29df5334ea) |
| 호환판의 날짜 근거 보강 | [114cbbf](https://github.com/jhchoi0309/Project-CHIRON/commit/114cbbf20b253539aa738d7e9b0de5015d56a3ce) |
| [공개 도구 7개 후보](../contest_seven/README.md) | [ae0acd1](https://github.com/jhchoi0309/Project-CHIRON/commit/ae0acd18f44aa32a22c25e6846ded84e56808216) |

아래 예시는 스캐너 2차 소스가 로컬 Git 이력에 있을 때 사용합니다. 다른 판본을 확인할 때는 `revision`에 해당 커밋의 전체 SHA를 넣으세요.

```sh
revision=42aa7582a8872e36b958ea8b5da74006abc715ab
context=$(mktemp -d)
git archive "$revision" | tar -x -C "$context"
docker build --pull --no-cache -t "chiron-contest:$revision" "$context"
```

외부 패키지와 기반 이미지가 바뀌면 같은 소스에서 빌드한 이미지라도 결과가 달라질 수 있습니다. 로컬 시험과 이미지 빌드의 결과만으로 공모전 승인 여부나 운영 상태를 판단할 수 없습니다.
