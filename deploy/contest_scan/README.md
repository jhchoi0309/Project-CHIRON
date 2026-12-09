# CHIRON 0.4.2 공개 공고 스캐너

`0.4.2-scanner.1`은 대학생과 구직자가 여러 분야의 공고를 찾아 근거와 마감을 비교하는 공개 조회판입니다. [전체 v0.4.2 공모전 후보](../contest042/README.md)가 수록한 공식 공고 15개를 그대로 읽습니다. 분야는 장학 4건, 인턴 4건, 채용 2건, 공모전 3건, 대외활동 2건입니다.

| 공개 도구 | 입력 | 결과 |
| --- | --- | --- |
| `search_opportunities` | 분야 하나 또는 전체 | 공고별 공식 출처, 신청 및 증빙 마감, 시각 정밀도, 저장 관측일 |
| `get_opportunity_evidence` | 목록에 있는 공고 ID 하나 | 게시일과 일정별 근거, 첨부 확인 상태, 지원 전 확인할 항목 |
| `compare_opportunity_deadlines` | 서로 다른 공고 ID 두 개 | 신청 마감 순서, 별도 증빙 마감, 같은 날의 시각을 알 수 없는 경우 |
| `get_coverage` | 없음 | 전체 및 분야별 저장 건수, 출처별 확인 건수와 최근 관측 시각 |

응답에 담긴 출처는 저장할 당시 확인한 공식 페이지입니다. 응답의 `checked_live_for_this_request`는 항상 `false`입니다. 시각이 없는 마감은 날짜까지만 비교하고, 게시일이나 증빙 마감을 확인하지 못한 항목은 `UNVERIFIED`로 표시합니다. 신청 가능 여부는 공식 상세 공고와 추가 조건을 확인해야 합니다. 설정 가능한 입력은 분야와 공고 ID입니다.

## 배포와 검증 범위

승인된 공개 MCP build.5의 관리형 HTTPS 인그레스, MCP SDK의 stateless HTTP, 읽기 전용 공개 데이터베이스와 정형 응답 구조를 따릅니다. 빌드 단계에서 검토한 자료를 SQLite로 만들고, 런타임은 읽기 전용으로 고정한 데이터만 엽니다. 등록한 네 도구는 공고 검색, 조회 및 비교만 수행합니다. 신청자 프로필과 개인 자격 판정, Application Copilot, 외부 웹 수집은 전체 후보와 별도 범위입니다. 운영자나 심사자의 계정 정보도 입력하지 않습니다.

기존 Core와 검토한 공고 원본은 변경하지 않았습니다. 컨테이너는 네 도구에 필요한 SDK와 읽기 전용 SQLite 데이터만 제공합니다. Python 패키지 설치 도구는 빌드 단계에 두고 비관리자 계정으로 실행합니다. 실제 배포에는 이 판본의 공식 검수와 운영 확인이 필요합니다.

빌더와 Linux CI는 저장소 루트를 빌드 컨텍스트로 두고 [스캐너 Dockerfile](Dockerfile)을 지정합니다. 루트 Dockerfile은 전체 v0.4.2 후보의 빌드에 사용합니다. 로컬 MCP SDK 검사는 다음 명령으로 실행합니다. 실제 컨테이너 연결은 전용 Linux CI에서 확인합니다.

```sh
export PYTHONPATH=src:deploy/be-my-agent:deploy/contest042:deploy/contest_scan
python -m unittest -v tests.test_contest_scanner
```
