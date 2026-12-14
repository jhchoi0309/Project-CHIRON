# Be My Agent 공모전과 빌더

## 12월 14일 통합한 실행 경로

저장소 루트의 Dockerfile과 `deploy/be-my-agent/Dockerfile.v040`은 기존 공개 wheel을 쓰는 0.4.0-build.5용이다. v0.4.2 설치에는 [공개 ZIP](RELEASE-0.4.2.md)을 쓴다. 공모전 후보별 Dockerfile, 빌드 조건과 검사 자료는 [커밋별 목록](BRANCH-INVENTORY.md)에서 확인할 수 있다. 아래 내용은 관측일 당시 기록이다.

## 12월 8일 22시 04분 공모전 검수 결과

공모전용 `0.4.2-contest.1`과 `0.4.0-build.5`는 Linux 검사 후 빌더 자동 검수에서 반려됐다. 장학금 조회 MCP는 운영 중이고 에이전트 `0.3.3-planb.1`은 검수 중이다. 필수 제출물은 세 건 중 한 건을 등록했다. [후보별 검증 결과와 운영 확인 절차](handoffs/2026-12-08-bemyagent-2204.md)

## 12월 8일에 확인한 두 후보

Plan B의 장학금 조회 MCP `0.3.3-build.5`는 운영 중이었다. Plan A는 `0.4.0-build.3`의 보안 검수 반려 후 수정한 `0.4.0-build.4`가 [PR #38](https://github.com/jhchoi0309/Project-CHIRON/pull/38)의 Linux 검사를 통과했다. 빌더는 21:08에 접수한 수정판도 자동 검수에서 반려했다. 빌더 검수와 에이전트 배포 상태는 [공모전 인수인계](handoffs/2026-12-08-bemyagent.md)에 따로 기록했다.

21:03 KST에 제출 페이지를 다시 열어 기획서와 선택 자료인 권리 증빙 PDF가 저장된 것을 확인했다. 필수 항목 세 개 중 기획서만 등록됐고 실제 시연 영상 링크와 운영 URL은 비어 있었다.

## v0.4.0 공개 wheel을 사용한 이식 후보

공개 wheel의 SHA-256을 확인해 기존 공개 도구 11개를 연결했다. 합성 포트폴리오로 QA와 고객지원의 로컬 서류를 준비하고 문항별 윤문을 검증하는 도구 2개를 추가했다. 공식 공고는 확인 날짜와 자료 범위를 함께 반환한다. 심사 채팅에서는 구조화 초안과 검토 결과를 제공한다. [v0.4.0 이식과 검증](../deploy/be-my-agent/v040-integration.md)

v0.4.0 Public Alpha의 설치본은 개인 컴퓨터에서 지원 서류를 준비한다. 공모전용 build.5와 build.6는 v0.3.3 계열이다. v0.4.0 이식은 공개 제품의 설치 검증 이후 별도로 진행하며, 운영 배포에는 보안 검수와 개인 비용 발생 여부 확인이 필요하다. [v0.4.0 공개 범위](RELEASE-0.4.0.md)

## 12월 4일에 확인한 공모전 어댑터

| 대상 | 확인한 기록 |
| --- | --- |
| build.5, `0b8b5e7` | 빌더 보안 검수를 통과했다. 공개 조회 도구 7개를 노출한다. |
| build.6, `ddf76e2` | 별도 빌더 리소스에 검수를 요청했다. Linux 컨테이너의 로컬 HTTP에서 11개 도구의 계약과 대표 호출을 검사했다. 전체 도구별 호출은 로컬 ASGI에서 확인했다. [자동 검사](https://github.com/jhchoi0309/Project-CHIRON/actions/runs/47333104762), [측정 원본](../deploy/be-my-agent/build6-local.json) |
| 운영 엔드포인트와 최종 제출 | 당시 기록에서 서버 단가와 크레딧 소진 후 처리를 확인하지 못해 운영 배포를 보류했다. 운영 에이전트의 자연어 응답 시간이나 차감액은 측정되지 않았다. 최종 제출 기록도 없다. [검수 및 운영 기록](../deploy/be-my-agent/build6-operations.md) |

저장소 루트의 Dockerfile은 고정된 v0.3.3 wheel로 공모전 전용 어댑터를 실행한다. 소스 이력을 Git에서 병합해도 주최 측의 배포 상태나 심사 결과가 갱신되지는 않는다. 아래 내용은 12월 2일까지 개발한 공통 계약과 리허설 기록이다.

## v0.3.3 공통 응답 계약

공개 연산 7개의 성공 응답에는 계약 이름, 연산 이름, 결과 객체가 들어간다. 로컬 점검은 이 응답의 JSON Schema와 MCP가 공개한 결과 객체 형식을 대조하고 전체 통신에 40초 한도를 적용한다. [공개 조회 재현](../verification/033/builder/stdio.json)

2026년 12월 2일 KST에 다시 확인한 공개 일정은 12월 4일 빌더 개방과 12월 11일 15시 제출 마감이다. [공개 알파의 로컬 설치](RELEASE-0.3.3.md)와 공모전 심사용 배포는 별도로 관리한다. [주최 측 일정](https://arena.aifactory.space/bemyagent)

2026년 12월 1일 KST, 대회 전용 페이지에 참가 신청 마감이 표시됐다. CHIRON 팀의 신청 여부는 확인하지 않았다. 이미 참가한 팀은 빌더 공개 뒤 작품을 배포하고 기획서 PDF, 5분 이하 시연 영상 링크, 운영 엔드포인트를 제출한다. [대회 전용 페이지](https://arena.aifactory.space/bemyagent) · [주최 측 규칙](https://aifactory.space/en/competitions/9323/rules)

| 일정 | 한국시간 |
| --- | --- |
| 참가 신청 | 종료 |
| 빌더 공개 | 2026-12-04 예정, 시각 별도 공지 |
| 작품 제출 마감 | 2026-12-11 15:00 |
| 심사 | 2026-12-15~12-18 |
| 결과 발표 | 2026-12-21 14:00 |

주최 측은 최종 작품의 빌더 배포를 요구한다. 외부 API와 모델을 사용하면 구성과 출처를 밝히고 이용 권리를 확인한다. 대회 전에 만든 작품은 제출 자료에 기존 부분과 이번 개선 내용을 구분해 적고 증빙을 첨부할 수 있다. 다른 공모전에 출품한 작품은 수상이나 수정 여부와 관계없이 참가 제한을 받는다. 개발·배포 기술 가이드는 빌더 공개 시 안내할 예정이다. 외부 MCP 전송 방식, 인증, 도구별 권한, 토큰과 시간 한도는 아직 확인할 수 없다. 심사용 프로필에는 합성 기록만 사용한다. 제출 마감부터 12월 21일 결과 발표까지 심사용 엔드포인트가 작동해야 한다. 이 기간에 운영사무국이 보완을 요청하거나 빌더 장애를 확인한 경우에는 안내받은 범위에서만 수정할 수 있다. CHIRON은 심사용 모델 설정과 수집 규칙도 함께 동결한다. [대회 규칙](https://aifactory.space/en/competitions/9323/rules)

## 0.3.2 빌더 연결 전 점검

MCP 의존성이 설치된 환경에서 아래 명령을 실행하면 임시 폴더에 합성 공고 5건을 만들고 공개 도구 7개의 입력 스키마와 응답을 로컬 JSON 어댑터와 MCP stdio에서 대조합니다. 검색한 공고와 원문 근거의 ID, 알 수 없는 인수와 개인 도구에 대한 거절, 실행 전후 공개 DB의 지문도 확인합니다. 결과의 `organizer_builder`는 주최 측 빌더에서 실제 호출하기 전까지 `NOT_TESTED`입니다.

```sh
python run_chiron.py builder-preflight
```

## 개발판의 공개 조회 계약

v0.3.2rc1의 로컬 빌더 어댑터와 MCP는 같은 공개 조회 함수 7개를 호출합니다. MCP 의존성이 설치된 환경에서 다음 명령으로 호출 이름과 인수의 JSON Schema를 확인합니다.

```sh
python run_chiron.py builder-contract
```

호출 예제는 아래 JSON을 `request.json`에 저장한 뒤 실행합니다. `--data-dir`은 미리 공고를 채운 공개 데이터 폴더입니다.

```json
{"contract":"chiron.public/v1","operation":"search_opportunities","arguments":{"keyword":"장학","limit":3}}
```

```sh
python run_chiron.py --data-dir ./chiron-data builder-call request.json
```

응답의 `result`에는 MCP와 같은 공고 ID와 근거가 담깁니다. 등록하지 않은 연산이나 인수는 거절합니다. 공개 SQLite는 읽기 전용으로 엽니다. 공식 빌더의 전송 형식이 확인되면 요청과 응답을 변환하는 어댑터에서 이 계약을 사용합니다. [공개 함수](../src/chiron/integrations/public_api.py), [로컬 어댑터](../src/chiron/integrations/builder.py)

## rc4 빌더 시연 리허설

MacBook Air M1에서 제품 커밋 `1069369`의 합성 장학·근로·대출 공고 5건을 새 임시 폴더에 만들었다. 공개 Streamable HTTP는 실제 루프백 소켓에서 두 번 연결했고, 공개 도구 7개가 모두 응답했다. 한국어 검색 후 한 공고의 상세·근거·변경 이력을 같은 ID로 읽었고 재접속 뒤에도 ID가 일치했다. 개인 DB는 생성되지 않았다. 별도의 임시 DB와 로컬 stdio에서는 합성 사용자 과업 6/6과 권한 해지 후 개인 조회 차단을 확인했다. 빌더와 연결한 횟수와 모델 호출 수는 0회다. [공개 HTTP 결과](../verification/rc4-quality/builder-rehearsal.json) · [로컬 개인 시연 결과](../verification/rc4-quality/builder-local-stdio.json)

다음 명령은 품질 게이트 도구가 있는 저장소 루트에서 실행한다. `python`은 MCP SDK가 설치된 검증용 Python이며 `../chiron-rc4-product`는 새 폴더다. 결과 파일과 가상환경은 제품 checkout 밖에 둔다.

```sh
git clone --no-checkout . ../chiron-rc4-product
git -C ../chiron-rc4-product checkout --detach 1069369ab65fe3def0ab51fe616a759306e65278
python -I scripts/verify_builder_rehearsal.py --product-checkout ../chiron-rc4-product --output builder-http.json
python -I ../chiron-rc4-product/benchmarks/operational/scholarship_protocol.py --output builder-stdio.json
```

12월 4일 이후에는 주최 측 가이드에서 빌더가 허용하는 전송·인증 방식을 확인한 뒤 합성 공고 하나의 검색, 상세 및 근거 조회를 같은 ID로 반복한다. 도구 목록, 원문 URL, 재접속 결과를 기록하고 심사용 엔드포인트가 실제로 응답해야 빌더 연결을 통과 처리한다.

## v0.2.2에서 확인한 심사 조건

주최 측은 마감 전 재제출을 허용하며, 제출한 에이전트는 결과 발표까지 수정할 수 없다고 안내합니다. 심사위원이 운영 엔드포인트를 실행해 반복 가능성과 실제 동작을 평가합니다. 실행 완성도는 30점, 기획과 실행 일치가 20점입니다. 작품 자체 오류는 평가에 반영되며 빌더 장애는 운영사 확인 후 재실행 또는 로그, 영상 대체가 가능합니다. 무상 AI 토큰 한도는 빌더 오픈 때 안내되며 외부 유료 서비스 비용은 참가자가 부담합니다. 별도 규칙 탭은 이번 조회에서 열리지 않아 이 항목들은 공식 소개 본문의 제출, 심사 조항에서 확인했습니다. [공식 접수, 심사 공고](https://aifactory.space/ko/competitions/9323)

시연 자료는 공개 공고와 합성 메모리로 실행한 로컬 기록입니다. 빌더에서 실제 공개 검색과 출처 조회 실패 안내, 합성 사용자 A/B의 권한 분리와 같은 질문의 재실행을 확인한 뒤 제출 여부를 결정합니다. 현재 빌더 주소, 인증, 실행 시간과 네트워크는 미검증입니다. [플랫폼 검증 범위](PLATFORM-COMPATIBILITY.md), [자연어 시나리오](NATURAL-LANGUAGE-EVALUATION.md)


## rc3 장학금 시연

MCP SDK가 설치된 Python에서 새 임시 DB와 로컬 stdio로 시연합니다. 프로필과 기존 수혜 1건을 입력한 뒤, 합성 생활비 지원의 자격과 중복 제한, 두 공고의 접수 시작일, 제출 서류, 초안을 차례로 확인합니다. 확인한 경험이 없는 상태와 경험 1건을 확인한 뒤의 초안을 따로 검사합니다.

```sh
python benchmarks/operational/scholarship_protocol.py
```

12월 4일에는 대회 페이지에서 빌더의 외부 MCP 연결 여부와 인증 방식, 호출 가능한 도구, 배포 단위, 토큰 한도를 먼저 확인하세요. 심사용 프로필에는 합성 정보만 넣습니다. 데이터 원본이나 상용 앱의 개인 프로필을 전송할 필요가 없습니다. 빌더가 발급한 운영 엔드포인트에서 검색부터 근거 확인까지 재현한 뒤 결과를 보관합니다. 공고에는 참가팀 지원 한도를 빌더 공개 시 안내한다고 적혀 있습니다. 외부 유료 서비스는 참가팀 부담입니다. [주최 측 제출 안내](https://aifactory.space/ko/competitions/9323)
