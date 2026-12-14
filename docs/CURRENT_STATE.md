# CHIRON 현재 상태와 착수 조사

## 12월 14일 공개 설치 기준

[공개 알파 v0.4.2](RELEASE-0.4.2.md)는 자격 확인과 지원 준비를 연결한다. 공모전 후보는 별도 실행 환경을 사용한다. [통합한 브랜치](BRANCH-INVENTORY.md)와 아래 날짜별 기록에서 당시의 검증 범위를 확인할 수 있다. [GitHub 게시 결과와 설치 검증](../verification/release-042/README.md)에서 태그와 ZIP 지문을 확인할 수 있다.

## 12월 8일 22시 20분 공모전 제출 확인

기획서의 세 질문을 Playground에서 확인하고 수정본을 등록했다. 제출 서버에서 내려받은 기획서와 기존 권리 증빙은 원본과 일치한다. 필수 1/3이며 에이전트 검수와 운영 시연이 남았다. [운영 시험 순서와 실행 이미지 검사 결과](handoffs/2026-12-08-bemyagent-2220.md)

## 12월 8일 22시 04분 공모전 검수 결과

공모전용 `0.4.2-contest.1`과 `0.4.0-build.5`는 Linux 검사 후 빌더 자동 검수에서 반려됐다. 장학금 조회 MCP는 운영 중이고 에이전트 `0.3.3-planb.1`은 검수 중이다. 필수 제출물은 세 건 중 한 건을 등록했다. [후보별 검증 결과와 운영 확인 절차](handoffs/2026-12-08-bemyagent-2204.md)

## 12월 6일 원문 대조 결과

연구 제품 `c54c8a0`에서 112개 제안 중 3개가 문장 대조를 통과했고 2개가 개발용 정답과 일치했다. 전체 식을 검증한 사례가 없어 기본 판정은 바뀌지 않았다. 실험 정책은 꺼져 있다. 아래 `cd41fb6`은 앞선 본문 탐색 단계의 제품이다. [최신 인수인계](handoffs/2026-12-06-semantic.md)

## 12월 6일 개발 기준

`main`에서 출발한 개발 소스의 제품 커밋은 `cd41fb6`이다. 튜닝 v2 공고 20건에서 대표 자격 문장을 찾은 공고는 10건에서 17건으로 늘었고, 기본 자격 판정은 104/260으로 유지됐다. 새 검토 경로는 근거를 모으는 단계다. 자동으로 자격 조건을 확정하지 않는다. [측정과 한계](../verification/generalization-1206/README.md), [12월 6일 인수인계](handoffs/2026-12-06-eligibility.md)

팀원이 이전 독립 100건을 이미 채점했고 일부 결과를 개발에 사용했다. 이후 미사용 표본 평가에는 새 계열을 준비한다. 준비도 규약은 이슈 #31에서 팀원 동의를 기다린다. 아래 12월 5일 내용은 인계 당시의 기록이다.

## 12월 5일 22시 팀 개발 기준

후속 개발의 기준은 `main`이다. PR #34 통합 커밋은 `18072ed640b133fd6e9046e005c45764bd0d8559`, 연구 제품과 채점기를 함께 고정한 커밋은 `c1635ee`, 실험 영수증을 담은 커밋은 `ab2197c`이다. 소스 패키지 버전은 `0.4.1rc2`다. 이미 만들어 둔 rc2 배포물은 아래의 `f0e4316`에서 빌드했다. [팀 인수인계](handoffs/2026-12-05-2200-KST.md), [버전 선언](../pyproject.toml)

기본 자격 정책 `off`는 공식 개발 공고 70쌍 중 44쌍에서 정답과 일치했고 65쌍을 유보했다. 두 증명 정책은 각각 39/70이어서 기본 동작에 적용하지 않았다. 별도 튜닝 20건 인계와 이슈 #31의 규약 동의를 기다리고 있다. 팀원 PR #21은 명시적 동의 전까지 열어 둔다. [연구 결과](../verification/scoped-eligibility/README.md), [준비도 규약 초안 2](READINESS-CONTRACT-DRAFT-2.md)

## 배포 후보와 공모전 동결본

12월 8일에는 Plan B의 장학금 조회 MCP `0.3.3-build.5`가 운영 중이었고, Plan A는 `0.4.0-build.3` 반려 후 수정한 `0.4.0-build.4`가 [PR #38](https://github.com/jhchoi0309/Project-CHIRON/pull/38)의 Linux 검사를 통과했다. 빌더는 21:08에 접수한 수정판도 자동 검수에서 반려했다. 21:03 KST에 확인한 제출 페이지에는 필수 항목 3개 중 기획서만 등록돼 있었다. 선택 증빙 PDF도 저장됐으며 시연 영상 링크와 운영 URL은 미등록 상태였다. [후보별 검수와 운영 기록](handoffs/2026-12-08-bemyagent.md)

v0.4.1rc2 제품 커밋은 `f0e4316`이다. 두 번 빌드한 배포 파일 15개가 각각 일치했다. 로컬 Mac과 GitHub의 macOS 15, Windows Server 2025, Ubuntu 24.04에서 같은 설치 ZIP으로 새 설치, v0.4.0에서의 업데이트, 개인 DB 이전과 백업 복원을 확인했다. rc2는 미게시 후보이며 일반 설치에는 공개판 v0.4.0을 사용한다. [배포 파일과 설치 시험](../verification/distribution-041rc2/README.md), [후보 설치와 복원](RELEASE-0.4.1rc2.md)

rc1 개발 평가에서 새 공식 공고 9건 중 전체 본문의 접수 상태가 일치한 공고는 6건이었다. 앞서 제품 `6955a42`를 고정한 뒤 평가한 공고 2건은 두 건 모두 일치했다. 개인별 조건부 자격의 독립 성능은 미측정이다. [9건의 접수 상태](../verification/final-041/generalization/README.md), [동결 후 2건](../verification/final-041/prospective/README.md)

Be My Agent용 v0.4.0 이식 후보가 공개 wheel에서 합성 QA와 고객지원용 지원 서류를 준비한다. 빌더 보안 검수와 운영 상태의 증거는 별도 기록한다. [빌더 이식 검증](../deploy/be-my-agent/v040-integration.md)

<!-- chiron:verified-state:start -->
## 검증 기록에서 읽은 현재 상태

| 항목 | 관측값 |
|---|---|
| 현재 소스 패키지 | `0.4.2` |
| 공개 알파 설치 대상 | `v0.4.2` |
| 게시를 확인한 릴리스 | [v0.4.2](https://github.com/jhchoi0309/Project-CHIRON/releases/tag/v0.4.2) |
| v0.3.1 기기 시험에 사용한 제품 | `0.3.1`, `13a8d814a75d58b34c5c038f580eb86c543a6747` |
| v0.3.1 Mac 회귀 시험 | 554개 중 552개 통과, 2개 생략, 실패 0개 |
| v0.3.1에서 복원한 공고 | ID와 대표 URL 218쌍 |
| v0.3.1 stdio와 Streamable HTTP | 공개 도구 7개. `get_coverage`, `get_opportunity`, `get_opportunity_evidence`, `get_opportunity_history`, `get_source_status`, `list_sources`, `search_opportunities` |
| v0.3.1 Mac Codex | L3 PASSED, L4 NOT_TESTED |
| 인하대 장학 개발 자료 (`0.3.0rc4` 재생) | 게시일 포함 마감 11/11, VERIFIED 3건, PARTIAL 8건. 본문만으로 7/11 |
| M01~M17 명세 전체의 판정 | 부분 구현 17개 |

[Mac 실측](../verification/v031/mac-device.json), [Codex](../verification/v031/codex.json), [인하대 재생](../verification/v030rc4/inha-development-replay.json), [배포 파일 지문](../verification/v031/distribution.json)
<!-- chiron:verified-state:end -->

## 공개 후 개발 중인 로컬 자격 기록

교육과 수혜 이력을 필요한 시점에 입력하고, 공고의 남은 자격과 서류를 상태별로 확인하는 기능을 개발 소스에 연결했다. 공식 릴리스와 공모전 빌더의 배포 범위는 각 버전의 기록을 따른다. [사용 절차](QUALIFICATION-READINESS.md), [개발 평가 재현](../verification/persistent-eligibility/README.md)

## v0.4.0 Public Alpha

공개 태그 `v0.4.0`은 검증한 제품 `2d0d301`을 가리킨다. 실제 사이트 자동 입력, 실제 지원자의 시간 절감, 독립 평가의 적격 재현율은 미검증이다. GitHub 첨부 16개를 다시 내려받아 보존한 제품 13개의 SHA-256을 대조하고, macOS에서 신규 설치와 이전 버전 업데이트를 확인했다. [재다운로드 기록](../verification/copilot-040/public-release/github-download.json), [GitHub 사전 릴리스](https://github.com/jhchoi0309/Project-CHIRON/releases/tag/v0.4.0)

동결 제품 `2d0d301`에서 공식 상세 공고를 읽고 사용자 확인 경험으로 로컬 서류를 작성하는 흐름을 검증했다. 개발 장학 공고에서 판정 일치는 44/70, 논리 경로를 포함한 정형 조건 회수는 22/37이었다. 소유자가 승인한 사실과 문서만 윤문에 사용한다. [설치와 공개 범위](RELEASE-0.4.0.md), [실제 사용자 검증](OWNER-APPLICATION-PILOT.md)

### 이전 출시 후보 0.4.0rc1

이전 로컬 후보는 `94a33c3`에서 만든 `0.4.0rc1`이다. 실제 개발 공고 70개 판정 중 44개가 팀 정답과 일치했고, 합성 기업 두 곳의 제출 서류와 문항은 20개 필수 항목을 충족했다. [후보 범위](RELEASE-0.4.0rc1.md), [공고별 판정](../verification/copilot-040/real-eligibility/necessary-study/README.md), [두 기업의 지원 과업](../verification/copilot-040/workflow-study/README.md)

### 이전 개발판 0.4.0.dev0

v0.4.0 개발 패키지는 제품 커밋 `7fe10d7`에서 빌드했다. Linux, Windows, macOS에서 기존 개인 DB의 스키마 3을 6으로 이전하고 권한과 합성 기록을 대조했다. [운영체제별 결과](../verification/copilot-040/native-7fe10d7.json) 이 개발판 검증 당시 공모전 빌더와 공개 설치본은 v0.3.3 계열이었다. 공개 장학 개발 입력에서 공고 구조와 판정 결과를 따로 측정했고, 소유자가 승인한 자료만 사용하는 로컬 프로필 경계를 시험했다. [개발 PR](https://github.com/jhchoi0309/Project-CHIRON/pull/23), [목록 재현](../verification/copilot-040/real-eligibility/outline.md), [프로필 경계 시험](../tests/test_extended_eligibility_040.py)

첫 개발판 `0.4.0.dev0`은 당시 공개 설치본과 분리된 CLI에서 개인 포트폴리오를 읽고, 합성 채용 과업으로 서류와 양식을 검증한다. 전이 문항을 보완한 뒤 같은 문항 14/15와 별도 QA 문항 7/7을 맞혔다. 실제 지원 준비 시간과 특정 기업의 운영 시스템 호환성은 별도로 측정해야 한다. [개발판 사용 가이드](APPLICATION-COPILOT.md), [지원 업무 평가](../BENCHMARK.md), [실제 ATS와 모의 양식](ATS-COMPATIBILITY.md)

## v0.3.3 공개 알파

공개 태그 `v0.3.3`의 제품은 `e215066`이다. macOS 회귀 667개 중 665개가 통과했고 Windows와 Linux 전용 2개는 생략했다. 최종 제품을 두 번 빌드하고, 로컬 설치 파일로 새 설치와 기존 데이터 이전을 확인했다. GitHub에 첨부된 파일 10개의 크기 및 SHA-256이 모두 로컬과 일치했고, 실제로 내려받은 설치 ZIP으로 macOS 새 설치와 업데이트를 확인했다. [다운로드본 설치 결과](../verification/v033/github-download-installed.json)

플랫폼별 검증 범위는 [배포 검증 기록](../verification/v033/README.md)에 있다.

## 0.3.3 개발판의 위치

2026년 12월 2일 17시 36분(KST), [PR #17](https://github.com/jhchoi0309/Project-CHIRON/pull/17)이 [`ea25946`](https://github.com/jhchoi0309/Project-CHIRON/commit/ea25946e68e82bb57257cb3e238611a12dd9a7af)에서 v0.3.2와 v0.3.3 소스, 내부 문서, 복원 번들을 `main`에 통합했다. 여기에 코드 검토본 `503ede72`가 포함되면서 [PR #16](https://github.com/jhchoi0309/Project-CHIRON/pull/16)도 병합 처리됐다. 두 PR의 작업 브랜치를 정리한 직후 원격에는 `main` 하나가 남았다.

개발을 이어갈 때는 최신 `main`을 사용한다. 과거 제품 커밋별로 실험을 재현할 때는 [최종 번들과 복원 명령](../checkpoints/v0.3.3/README.md#복원)으로 원래의 46개 개발 커밋을 불러온다. v0.3.3 설치 파일과 환경별 검증 범위는 [공개 알파 안내](RELEASE-0.3.3.md)에서 확인한다. v0.3.1 당시의 배포 해시와 장비 결과는 [이전 릴리스](RELEASE-0.3.1.md)에 보존했다.

## 0.3.3 개발 이력 복원

`CHIRON-v0.3.3-4a309ec.bundle`을 별도 저장소에 복원했다. 저장한 파일의 SHA-256은 `7198575d737baad5757d275bdad42d8d44b8e7993685a6e0d323b2d95baed396`이다. 복원한 `4a309ec`에서 Git 객체 무결성을 검사했고, 조상 이력에 v0.3.2 제품 `7a23d3e`와 검증 커밋 `951d887`이 차례로 들어 있음을 확인했다.

수집기 수정은 `5a8a5d1`, 모델 호출과 응답 재생의 비교 기록을 검사하는 코드는 `14f53f6`에 있다. 수집 결과는 보관한 원문에서 재생했고 팀원이 보관한 장학금 20건은 계속 봉인했다. [엔진별 측정 기록](../verification/033/README.md), [모델 비교 조건](../verification/033/continuous/README.md)

## 0.3.2 통합 개발

제품 `7a23d3e`를 설치했고, 개발 회귀 624건 중 622건 통과, 다른 OS 전용 2건 생략, 실패 0건이었다. PR #15 이후 소스의 결과는 [이번 개발 검증](../verification/032-next/README.md)에 기록했다. 팀원 보관 장학금 20건, 실제 빌더 호출, 운영 수집기의 직접 접속은 각각 별도 결과가 필요하다.

## 0.3.2rc1 개발 측정

MacBook Air M1 8GB에서 제품 커밋 `4766e2651990b545e2f86dfc4ce0f5f84f72d6ec`으로 개발판을 설치했다. Python 3.14.7 전체 회귀 593개 중 591개가 통과했고, Windows DACL과 Linux 확장 속성 시험 2개는 생략했다. 공개용 ZIP의 파일 161개, 설치된 빌더의 공개 조회 7개, 공개 DB 스키마 7에서 8로 이전한 뒤의 공고 일치를 확인했다. [개발판 회귀](../verification/prebuilder-oss/validation/dev-314.json), [설치한 패키지](../verification/prebuilder-oss/package/receipt.json), [엔진별 실험](../verification/prebuilder-oss/README.md)

## v0.3.1 Local-first Career Intelligence

알파 공개 파일은 합성 공고 한 건을 포함한다. 실장비와 독립 자료에서 확인한 결과는 고정 제품 커밋에 귀속한다. [릴리스 및 설치 범위](RELEASE-0.3.1.md)

## rc6 개발 후보

번호를 붙인 지원 자격은 표제에 명시된 연산, 각 항목의 원문 위치, 목록이 끝나는 지점을 함께 확인한다. 첨부나 예외가 남으면 어떤 근거가 더 필요한지 표시한다. 제품 커밋은 `5f52167`이다. 팀원이 보관하는 장학금 20건의 독립 평가와 Windows·Ubuntu 실장비 검증을 다음 단계로 둔다. [후보 보고서](RELEASE-0.3.0rc6.md), [개발 표본과 검증 기록](../verification/v030rc6/README.md)

## rc5 개발 후보

장학금 판정은 공식 원문의 필수 조건을 모두 확인했는지 기록합니다. 판단을 유보하면 학생이 답할 질문과 공식 출처에서 더 확인할 항목을 구분합니다. 기존 합성 회귀와 별도로 준비한 새 개발 자료의 결과를 각각 기록했습니다. 팀원의 독립 평가 20건은 남아 있습니다. [판정 기준과 개발 결과](RELEASE-0.3.0rc5.md), [실험 기록](../verification/v030rc5/README.md)

## rc4 개발 후보

학생이 확인할 수 있는 변화는 정정 전 자격에 의한 오판 수정, 마감 판단, 동시 신청과 수혜 구분, 확인된 경험 검색입니다. [후보 보고서](RELEASE-0.3.0rc4.md), [구현 상태표](modules/rc4-implementation-audit.md)

## 2026년 12월 1일, rc3 개발 후보

현재 개발판은 공고 자격과 추천 후보를 별도로 평가합니다. 공식 장학금 관측 33건을 기존 개발 관측 4건에 더했습니다. 새로운 33건 중 게시된 접수 기간 안에 든 항목은 확인 시점에 10건이었습니다. 직접 수집과 실제 앱 검증은 아래 버전별 기록을 따릅니다. [rc3 개발 결과](RELEASE-0.3.0rc3.md), [검증 범위](../verification/v030rc3/README.md)

## 2026년 12월 1일, v0.3.0rc2 설치 통합

12월 1일 21시 27분 KST에 v0.3.0rc2를 GitHub 사전 릴리스로 게시했습니다. 태그는 검증한 소스 `3a542a6`을 가리킵니다. 배포 파일 10개를 다시 받아 모두 원본과 대조했습니다. [배포 기록](../verification/v030rc2/github-publication.json), [릴리스](RELEASE-0.3.0rc2.md), [설치 절차](AGENT-INSTALL.md) 팀의 [장학금 제안 원본](idea-money-urgent-students.md)에서 채택한 범위는 [장학금 시연](SCHOLARSHIP-MVP.md)에 있습니다.

## v0.3.0rc1 제품과 측정

v0.2.2rc2의 병합 커밋 `85cbde5`에서 별도 브랜치를 시작했습니다. 공유 개인 저장소, 프로그램별 공고 해석, 자격과 추천, 이력서 인용 및 지원서 검증, Scholarship Mode를 같은 Core에 연결했습니다. [아키텍처](../ARCHITECTURE.md), [파일과 권한](LOCAL-MEMORY.md)

| 범위 | 확인 결과 |
| --- | --- |
| 공개 DB와 회귀 | M1에서 공고 ID와 대표 URL 218/218쌍을 복원했습니다. 전체 358개 중 통과 356개, 다른 OS 전용 생략 2개, 실패 0개입니다. |
| 공개 통신과 실제 앱 | REST 3/3, stdio와 Streamable HTTP에서 각각 공개 도구 7/7을 호출했습니다. 실제 앱에서는 M1 Codex CLI의 L3 1/9, 자연어 L4 0/9입니다. |
| 기존 대학 회귀 | 개발에 쓴 다섯 대학에서 마감 제공 4/4, 자격 제공 3/4, 반환한 자격 정확도 3/3입니다. [측정 원자료](../verification/v030rc1/README.md) |
| 공용 메모리 | M1에서 별도 로컬 MCP 세션 세 개로 저장, 조회, 권한 제한, 동시 수정 충돌과 재시작을 확인했습니다. |
| 장학금 | 공식 웹에서 검토한 저장 표본 4건과 합성 시연 5건을 구분합니다. 팀의 독립 장학금 20건은 확보를 기다립니다. |
| 통신 | 로컬 REST와 Streamable HTTP 소켓, stdio를 확인했습니다. 외부 HTTPS 연결과 기관별 클라이언트의 자연어 도구 선택은 미검증입니다. |
| 직접 수집 | 현재 M1에서 서울대 지정 게시판은 DNS와 robots 확인에서, 한국장학재단은 robots 확인에서 멈췄습니다. 직접 상세 저장 0건입니다. |

[검증과 제약](../KNOWN_ISSUES.md), [장학금 시연](SCHOLARSHIP-MVP.md), [플랫폼별 실제 범위](PLATFORM-COMPATIBILITY.md)

## v0.2.2rc2 보존 기준

**2026년 11월 29일 KST, v0.2.2rc2.** 검증 키트는 제품 커밋 `0c9a6a1`을 담습니다. 키트에서 새로 복제해 실행한 MacBook Air M1의 시험은 337개 통과, Windows와 Linux 전용 2개 생략, 실패 0개였습니다. [원본 결과와 키트 해시](../verification/rc2/README.md)

| 확인할 범위 | 결과 |
| --- | --- |
| 수집 엔진 | 순천대 필드, 서울대와 국민대 상세 식별, 중부대 페이지 이동의 재현 자료에서 결함을 수정했습니다. 게시판 구조와 비교 결과는 [rc2 릴리스 기록](RELEASE-0.2.2rc2.md)에 있습니다. |
| 직접 HTTPS | 이 Mac 세션에서는 기존 10곳과 독립 5곳이 DNS 단계에서 멈췄습니다. 독립 발췌문에서 마감 제공은 3/4, 반환값 정확은 3/4였습니다. [직접 요청과 평가 결과](../verification/rc2/README.md) |
| 설치와 전송 | M1에서 공고 ID와 URL 218쌍, REST 3개 경로와 MCP의 두 전송 방식을 확인했습니다. 이전 rc1 Actions에서는 macOS 15, Ubuntu 24.04와 Windows Server 2025 러너가 설치와 통신을 통과했습니다. [rc1 CI](../verification/run-46162002022.md), [rc2 실기](TESTING-MATRIX.md) |
| 클라이언트 | 실제 도구 호출 L3 통과는 Codex CLI 1/9입니다. 자연어 모델 L4는 0/9, 미실행입니다. 나머지 운영체제와 CLI는 [장비별 명령](DEVICE-VERIFICATION.md)과 [클라이언트 판정](CLIENT-VERIFICATION.md)을 따릅니다. |
| 다음 시험 | Ryzen Windows 데스크톱으로 공식 게시판을 직접 읽습니다. MSI의 Windows 신규 설치와 Ubuntu 게스트, 24시간 운영 및 나머지 CLI도 검증 대상입니다. [로드맵](../ROADMAP.md), [남은 결함](../KNOWN_ISSUES.md) |

아래 착수 조사는 2026년 11월 28일의 기록입니다.

## 기존 시스템

| 자산 | 소스와 구현 | 검증과 재사용 |
| --- | --- | --- |
| Inha Public Notice | 별도 체크아웃 `inha-public-notice-reader`, `3b8a35b`. Python 3.12+, MCP SDK 2 계열, `app/service.py`, K2Web, Job Inha, 일정, 도서관 JSON, 별도 DB 없이 읽기 | 오프라인 68 통과. 기존 공개 도구로 공지 및 원문의 날짜 근거를 가져옵니다. |
| Opportunity Radar | 별도 체크아웃 `opportunity-radar`, `4121fd3`. Python 3.12+, MCP SDK 1 계열, `service.py`와 CSV 레지스트리, HTML, RSS/Atom, JSON, 기업별 어댑터 | 기존 238 통과. 도구의 `source_results`, `source_failures`, 페이지 상한을 읽습니다. |
| 인프라 | 두 기존 프로젝트의 Cloud Run 문서와 운영 MCP 표본을 확인했습니다. | CHIRON은 릴리스에서 로컬 실행을 우선합니다. [비용과 선택 의존성](../DEPENDENCIES.md) |
| im-poet | 착수 당시 공개 저장소를 확인했습니다. | 당시 제품의 지원서 윤문 후보로 검토했습니다. 현재 저장소 문서의 작성 기준은 [문서 작성 안내](DOCUMENTATION.md)에 있습니다. |

기존 수집기와 테스트는 제자리에서 읽고 검증했습니다. 기존 Git 상태에서 인하대 체크아웃은 origin보다 커밋 1개 앞섰고 추적되지 않은 시스템 파일이 있었습니다. Opportunity Radar는 변경 없는 main이었습니다.

## 시장과 기술

| 후보 | 공개적으로 확인한 기능 | v0.1.0의 판단 |
| --- | --- | --- |
| 유니뷰 | 대학 공지 확인과 알림 | 대학 수집이 이미 성립하는 수요라는 근거로 활용. 내부 수집 방식이나 정확도는 자료 없음. [서비스 소개](https://play.google.com/store/apps/details?hl=ko&id=com.uniview.allconnect) |
| 링커리어 | 대외활동, 공모전, 채용, 동아리 공고 | 기존 레지스트리의 교외 탐색 범위 비교. [등록 안내](https://linkareer.com/manage/guide/1) |
| 자소설닷컴 | 기업 채용 탐색과 자기소개서 지원 | 국내 지원 준비 기능의 비교 후보. [서비스 소개](https://jasoseol.com/) |
| Handshake | 학생 구직과 직무 추천 | 해외 개인화 비교 후보. [서비스 소개](https://joinhandshake.com/students/) |
| Simplify Copilot | 지원서 자동 입력, 트래커 추가, 조건부 초안 생성 | 지원 준비와 근거 검증 흐름을 비교할 후보. [공식 문서](https://help.simplify.jobs/help/articles/2415391-use-copilot-to-autofill-applications) |
| Scrapy / Scrapling | 범용 크롤러, 파서와 구조 변화 대응 기능 | 기존 프로젝트의 수집 모듈 재사용과 제한적 규칙 실행으로 시작. 규모, 구조 변동에서 우위가 측정되면 검토. [Scrapy](https://github.com/scrapy/scrapy), [Scrapling](https://github.com/D4Vinci/Scrapling) |
| Firecrawl | 웹 연구, 추출 및 사용량 기반 요금 | 유료 API 없이 현재 범위의 검증을 진행했습니다. [Agent 문서](https://docs.firecrawl.dev/features/agent), [요금](https://www.firecrawl.dev/pricing) |

새 출처의 수집 규칙을 독립적으로 검증하고, 추천 결과에서 공고와 사용자 경험의 근거를 재현하는 능력을 비교 가설로 삼았습니다. 같은 조건을 적용한 상용 서비스 비교 실험은 [후속 로드맵](../ROADMAP.md)에 있습니다.

## v0.2.0rc1 초기 측정

당시 기능과 독립 평가, 실행 환경은 [v0.2.0rc1 보고서](RELEASE-0.2.0rc1.md)에 있습니다. 수집 규칙의 개발과 검증에 사용한 학교와 페이지는 [실측 표본](../benchmarks/fieldwork/README.md)에 기록했습니다.
