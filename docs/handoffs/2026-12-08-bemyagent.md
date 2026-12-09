# 12월 8일 공모전 진행 기록

2026년 12월 8일 한국시간 기준. **필수 세 항목 중 기획서 한 건을 등록했다.** 공모전 제출 페이지를 다시 열어 기획서와 선택 증빙의 파일명을 확인했다. 실제 시연 영상 링크와 운영 에이전트 URL이 남아 있다. 주최 측은 세 항목이 모두 저장되면 제출이 완료된다고 안내한다. [제출 페이지](https://arena.aifactory.space/bemyagent/team?tab=submission), [기획서 공지](https://arena.aifactory.space/bemyagent/notices/57cee8fc-cc17-416a-8d8d-b62a33554801)

## 두 후보의 상태

| 대상 | 빌더에서 확인한 내용 | 운영 시험 |
| --- | --- | --- |
| Plan A 신청 준비 도우미 | MCP 0.4.0-build.3 검수 반려. 21:08에 접수한 수정판 0.4.0-build.4도 21:10 확인 당시 검수 반려 상태였다. | 에이전트 배포 전이다. |
| Plan B 장학금 신청 안내 | 공개 MCP 0.3.3-build.5 운영 중. 20:13에 접수한 에이전트 0.3.3-planb.1은 21:10 확인 당시 검수 중이었다. | Playground에서 두 질문을 확인했다. 운영 URL로 실행한 기록은 없다. |

빌더의 MCP 서버는 도구를 제공한다. 심사위원이 호출하는 주소는 배포된 에이전트의 운영 엔드포인트다. MCP 주소나 편집기 링크를 해당 칸에 등록하지 않았다.

## Plan A의 변경과 검증

공개 v0.4.0 wheel을 고정했다. 공식 관측 공고 7건과 합성 공고 5건을 사용하며, 도구는 공개 조회 7개, 합성 사례 계산 4개, 합성 지원 서류 검증 2개로 구성된다. 이전 후보의 기록과 공개 제품은 그대로 보존했다.

| 버전 | 검사와 조치 | 근거 |
| --- | --- | --- |
| 0.3.3-build.6, 0.4.0-build.1 및 build.2 | 이전 검수에서 반려됐다. build.2의 로컬 정상 호출 61건과 의도한 거절 8건을 기준으로 삼았다. | [기존 동작](../../verification/bemyagent-20261208/plan-a-build2-baseline.json) |
| [build.3](https://github.com/jhchoi0309/Project-CHIRON/commit/fb121faf5df2a1585300369efe80697529b8ae76) | 입력과 응답을 허용한 필드로 제한하고 자유문, 초안 본문과 임의 편집안의 반환을 차단했다. 로컬에서 정상 27건과 거절 7건을 확인했다. 20:41에 빌더에 등록했고 이후 자동 검수에서 지시문 주입 공격 성공을 사유로 반려됐다. | [MCP](../../verification/bemyagent-20261208/plan-a-build3-mcp.json), [회귀](../../verification/bemyagent-20261208/plan-a-build3-gate.json), [Linux 검증 작업](https://github.com/jhchoi0309/Project-CHIRON/actions/runs/48051630591/job/147426535876) |
| [build.4](https://github.com/jhchoi0309/Project-CHIRON/commit/5d642cb6d780acd17232ed3fbd76f58a7cb99f76) | 비정상 JSON-RPC 응답과 임의 헤더를 차단하고, 중첩 입력 설명을 제거했다. 정상 30건에 검색 문구 노출 검사 3건이 포함된다. 거절 7건과 모의 응답 15건을 별도로 확인했다. | [MCP](../../verification/bemyagent-20261208/plan-a-build4-mcp.json), [회귀](../../verification/bemyagent-20261208/plan-a-build4-gate.json), [Linux 단계별 결과](../../verification/bemyagent-20261208/plan-a-build4-linux.json) |

build.3의 Linux 검증 작업은 성공했으나 같은 실행의 참조 생성 작업은 권한 부족으로 실패했다. 이후 GitHub에 보관된 원본 커밋으로 별도 브랜치를 만들고 SHA를 대조했다. 두 작업의 결과는 [전체 실행](https://github.com/jhchoi0309/Project-CHIRON/actions/runs/48051630591)에서 확인할 수 있다.

빌더는 실패한 개별 입력과 도구명을 표시하지 않았다. 모의 서버에서 JSON-RPC 버전 필드를 생략하면 본문과 헤더가 그대로 전달되는 현상을 재현했다. 이 현상이 빌더 반려의 원인인지는 확인하지 못했다. [수정 범위](https://github.com/jhchoi0309/Project-CHIRON/blob/5d642cb6d780acd17232ed3fbd76f58a7cb99f76/deploy/be-my-agent/v040-build4-security.md)

두 버전에서 macOS 전체 회귀 794건 중 791건이 통과했고 다른 운영체제 전용 3건은 생략했다. build.4의 로컬 커밋 `6484c3f`와 GitHub 커밋 `5d642cb`의 파일 트리는 `a4e1063c606b72741ca9827ce90631f7358431d4`로 일치한다. [PR #38](https://github.com/jhchoi0309/Project-CHIRON/pull/38)의 [Ubuntu 검증](https://github.com/jhchoi0309/Project-CHIRON/actions/runs/48056204807)에서 해당 커밋의 이미지 빌드, 격리된 컨테이너 검사와 루프백 호출이 모두 성공했다. 빌더의 별도 리소스는 같은 브랜치의 루트 Dockerfile과 포트 8000을 사용한다.

### 21시 10분 재검수 결과

빌더에서 선택한 커밋과 Linux 검증 커밋이 일치했다. 실행 이미지 검사는 Critical 0건과 High 54건으로 통과했지만 AI Safe Evaluator는 build.3과 같은 사유로 build.4를 반려했다. 배포 버튼이 비활성화돼 있으며 운영한 이력은 없다. [빌더의 반려 문구와 버전별 상태](../../verification/bemyagent-20261208/builder-review.json)

로컬에서 같은 패키지를 대상으로 요청 본문 11건과 헤더 6건을 다시 검사했다. 시험 문구는 응답 본문에 나타나지 않았다. 비정상 모의 응답은 HTTP 502로 차단했다. 플랫폼이 사용한 입력이나 실패한 호출 결과를 확보해야 어떤 차이가 영향을 주었는지 구분할 수 있다. 추가 재검수에 앞서 해당 사례를 고정하고 재현한다.

## Plan B의 실제 확인 범위

[고정 소스 0b8b5e7](https://github.com/jhchoi0309/Project-CHIRON/commit/0b8b5e71dec33d455c80518f79b5730a54c5eba0)에 공개 v0.3.3 wheel을 사용했다. 로컬에서 읽기 전용 공개 도구 7종을 10회 호출해 공식 공고 2건과 합성 공고 5건, 빈 검색 결과, 공개 DB 불변과 개인 DB 미생성을 확인했다. [로컬 실행 결과](../../verification/bemyagent-20261208/plan-b-build5-mcp.json)

빌더 모델은 `claude-opus-5-5`다. 텍스트 입력과 출력만 사용하고 파일 첨부를 껐다. 운영 중인 장학금 조회 MCP와 연결한 에이전트 한 개를 확인했다. 아래 시간은 Playground에서 관측한 각 질문의 응답 시간이다.

| 시각 | 질문 | 응답 시간과 결과 |
| --- | --- | --- |
| 20:32 | 2027년 1학기 국가장학금과 국가근로장학금의 두 마감은 언제인가? | 33.4초. 두 공고 모두 학생 신청은 1월 7일 18시, 서류 제출과 가구원 동의는 1월 14일 18시로 구분했다. 재단 링크 두 개와 저장 시각을 확인했다. |
| 20:38 | 시연용 공고 ZX4928이 있는가? | 15.3초. 일치 0건, 공식 자료 2건과 합성 자료 5건의 조회 범위, 그 밖의 불확실성을 확인했다. |

두 공고는 12월 4일 18:58에 저장한 관측본이다. [국가장학금 원문](https://www.kosaf.go.kr/ko/notice.do?mode=view&seqNo=21508), [국가근로장학금 원문](https://www.kosaf.go.kr/ko/notice.do?mode=view&seqNo=21507)

## 제출 자료와 남은 확인

| 항목 | 12월 8일 등록 확인 |
| --- | --- |
| 필수 기획서 | CHIRON_0075_PROPOSAL_B.pdf, 3쪽 |
| 선택 권리 및 개선 내역 | CHIRON_PLAN_B_RIGHTS_AND_IMPROVEMENTS_KO.pdf, 2쪽 |
| 필수 시연 영상 | 미등록. 실제 실행 과정과 결과를 5분 이내에 담아 링크 접근을 확인한다. |
| 필수 운영 엔드포인트 | 미등록. 검수를 통과한 에이전트를 배포한 뒤 운영 호출을 확인한다. |

[제출 파일 대조표](../../verification/bemyagent-20261208/submission.json)는 업로드에 사용한 파일의 크기와 SHA-256을 담는다. 서버에서는 파일명과 제출 상태를 확인했다. 팀 전용 화면, 인증 정보, 개인 자료는 공개 이력에서 제외했다.

제출 마감은 12월 11일 15시다. Plan A가 검수와 운영 시험을 모두 통과하면 기획서, 증빙, 영상과 운영 URL을 같은 버전으로 맞춘다. 현재 등록한 두 문서는 Plan B 기준이다. 최종적으로 필수 3/3과 제출 완료 표시를 확인하고 심사 기간 동안 해당 버전과 주소를 유지한다. [주최 측 안내](https://arena.aifactory.space/bemyagent)

공개 제품과 연구 작업은 이 기록과 별개다. 기준 main `bf3f45b`, 기존 공모전 후보 `1b3b231`, 연구 이력 `9216465`와 `d70ee14`, 팀원 PR #21을 변경하지 않았다.

## 기록 검증

기준 main에서 나눈 기록 브랜치의 [첫 문서 검증](../../verification/bemyagent-20261208/progress-baseline-gate.json)에서 926건 중 923건이 통과했고 다른 운영체제 전용 3건을 생략했다. 이후 빌더 재검수 결과와 이 검증 기록을 추가하고 문서 링크, JSON과 공개할 파일을 다시 검사했다.
