# PROJECT CHIRON 개발 체크포인트 이력

## 2026년 12월 14일, v0.4.2 게시 확인

[PR #53](https://github.com/jhchoi0309/Project-CHIRON/pull/53)의 병합 커밋은 `d65e68e`다. [공개 태그](https://github.com/jhchoi0309/Project-CHIRON/releases/tag/v0.4.2)는 `6206203`을 가리킨다. 설치 ZIP의 제품 커밋과 일치하고, 첨부 파일 16개가 모두 게시 전 지문과 일치했다. [검증 결과와 범위](verification/release-042/README.md)

## 2026년 12월 14일, v0.4.2 공개 알파 통합

기준은 `bf3f45b`다. 원격 작업 브랜치 40개 중 22개는 이미 기준 커밋에 포함돼 있었다. 나머지 18개의 변경을 검토해 공모전 도구, 검증 자료와 제품을 통합했다. 외부 포크의 제안 #21과 #52는 범위에서 제외했다. [커밋별 통합 내역](docs/BRANCH-INVENTORY.md), [설치와 변경점](docs/RELEASE-0.4.2.md)

## 12월 8일 22시 20분 공모전 제출 확인

기획서의 세 질문을 Playground에서 확인하고 수정본을 등록했다. 제출 서버에서 내려받은 기획서와 기존 권리 증빙은 원본과 일치한다. 필수 1/3이며 에이전트 검수와 운영 시연이 남았다. [운영 시험 순서와 실행 이미지 검사 결과](docs/handoffs/2026-12-08-bemyagent-2220.md)

## 12월 8일 22시 04분 공모전 검수 결과

공모전용 `0.4.2-contest.1`과 `0.4.0-build.5`는 Linux 검사 후 빌더 자동 검수에서 반려됐다. 장학금 조회 MCP는 운영 중이고 에이전트 `0.3.3-planb.1`은 검수 중이다. 필수 제출물은 세 건 중 한 건을 등록했다. [후보별 검증 결과와 운영 확인 절차](docs/handoffs/2026-12-08-bemyagent-2204.md)

## 2026년 12월 8일, 공모전 후보 검증과 제출 기록

Plan A의 `0.4.0-build.3` 검수 반려 후 [PR #38](https://github.com/jhchoi0309/Project-CHIRON/pull/38)에서 `0.4.0-build.4`의 Linux 검사를 통과했다. 빌더는 21:08에 접수한 수정판도 자동 검수에서 반려했다. Plan B의 장학금 조회 MCP `0.3.3-build.5`는 운영 중이었다. 21:03 KST에 제출 서버에서 기획서와 선택 증빙 PDF를 확인했다. 필수 항목은 1/3으로, 실제 시연 영상 링크와 운영 URL이 남아 있었다. [공모전 검수와 운영 인수인계](docs/handoffs/2026-12-08-bemyagent.md)

## 2026년 12월 8일, 공모전 실행 이미지 점검

후보 `403e625`의 도구와 버전을 보존하고 Python 설치 도구 분리와 Debian 갱신 검사를 추가했다. [로컬 결과와 리눅스 확인 절차](docs/handoffs/2026-12-08-contest-image.md)에 빌더에서 확인한 경고와 원인 미확정 범위를 구분했다.

## 2026년 12월 8일, 공모전 전용 0.4.2 개발 후보

통합 개발판 `bf3f45b`에서 공개 공고 7건과 합성 추천서 판본 대조, 직무별 지원서 준비를 세 도구로 분리했다. 로컬 검사 43건을 통과했다. [검증 범위와 빌더 인계](deploy/contest042/README.md)에 리눅스 컨테이너, 공식 검수와 운영 확인 절차를 남겼다.

## 2026년 12월 8일, 공모전 v0.4.0 응답 검증

[공모전 전용 후보와 모의 응답 비교](deploy/be-my-agent/v040-build5-security.md)에서 잘못 연결된 근거와 일반 오류 뒤의 확장 도구 실행을 확인했다. 이전 후보에서 정상으로 처리한 18건을 새 후보가 모두 차단했다. 공개 배포 채널과 기존 빌더 버전은 유지했다. 주최 측 반려 원인은 확인되지 않았다.

## 2026년 12월 6일, 조건 추출과 판정 분리

PR #36의 `db984f9`에서 시작해 `c54c8a0`에서 비교 실행기를 고정했다. 본문 모델의 조건 제안과 원문으로 확인한 문장, 논리식 검증을 나눴다. 합성 식 4건은 복원했으나 튜닝에서는 첨부 범위 14건, 본문 범위 5건, 공고 식별 1건이 막혔다. [검증과 다음 작업](docs/handoffs/2026-12-06-semantic.md)

## 2026년 12월 6일, 자격 본문과 판정 시점

기준 `00b2822`에서 공개 수치 재검산과 비교 규약 `2d78093`, 첫 구현 `d06d859`, 첨부 판본과 증거 기준일을 보강한 `cd41fb6` 순서로 검증했다. 기본 정책이 미래 학적으로 탈락시킨 합성 반례를 수정했다. 실험 거절 정책은 양성 통제 0/2로 낮아졌다. 개발용 튜닝의 최종 판정은 변하지 않았다. [실행 기록](verification/generalization-1206/README.md), [개발 인계와 최종 통합 확인법](docs/handoffs/2026-12-06-eligibility.md)

## 2026년 12월 5일, 연구 이력 통합과 22시 인수인계

PR #34를 통합한 `main` 커밋은 `18072ed640b133fd6e9046e005c45764bd0d8559`이다. 실험 구현 `c24d7cb`, 동결 제품과 채점기 `c1635ee`, 검증 체크포인트 `ab2197c`를 원래 순서로 재현할 수 있다. 실험 정책의 기본 비활성화, DB 이전과 롤백, 권한, MCP를 포함한 집중 검사 39개가 모두 통과했다. 연구 체크포인트의 macOS 전체 회귀는 891개 중 888개 통과, 운영체제 전용 3개 생략이었다. [검증 내역](verification/scoped-eligibility/environment/README.md), [세 운영체제의 설치 및 합성 지원 시험](https://github.com/jhchoi0309/Project-CHIRON/actions/runs/47512505477)

공개 설치판은 v0.4.0이고 미게시 배포 후보의 제품 커밋은 `f0e4316`이다. 후속 개발은 `main`에서 시작한다. 연구 결과와 분할별 인계 상태, 보관용 브랜치와 남은 PR은 팀 인수인계에 기록했다. [인수인계](docs/handoffs/2026-12-05-2200-KST.md), [rc2 설치 검증](verification/distribution-041rc2/README.md)

## v0.4.1rc1 복구 브랜치

최종 검증 `f5f2bb2`와 이전 검증 `491e5d5`를 각각 원래 Git 번들에서 복원하고 두 커밋을 부모로 연결했다. 설치 기준은 `8d0470f`의 ZIP이다. 이전 계열이 남긴 동결 후 두 공고, 다른 시각의 정정 실패, 설치와 회귀 영수증을 [검증 기록](verification/final-041/README.md)에 함께 보관한다.

## 2026년 12월 5일, v0.4.1rc1 검증

기준 `87bf217`에서 신규 공식 공고와 합성 시나리오를 `ff5a969`에 고정했다. 기간과 제출 서류 검사는 `cfaaf6d`, 여러 구절의 의미 검증과 패키지 버전은 `e545442`에 반영했다. 실제 설치한 ZIP은 문서를 보완한 `8d0470f`에서 만들었다. 원래 10건의 다섯 지표와 새 공식 공고 9건의 판정은 기준 제품과 같았으며, 합성 반례에서 잘못 결합한 필수 조건과 뒤집힌 기간의 오마감을 바로잡았다. 독립 정답 담당자와의 규약 합의는 이슈 #31에서 진행한다. 공모전 빌더와 공개 설치 대상은 v0.4.0이다. [제품 검증과 자료](verification/final-041/README.md)

## 2026년 12월 5일, v0.4.1 검토용 소스 후보

`fb38557`에서 분기한 제품 커밋은 `8080f3b`이다. 같은 실제 개발 공고에서 마감과 자격조건을 더 읽었으며 70개 개인별 판정은 그대로였다. 공개 설치 버전은 v0.4.0으로 유지한다. [고정 입력의 전후 평가와 재현 자료](verification/readiness-041/README.md)

## 공고별 조건부 지원 준비와 자격 기록

2026년 12월 5일, 원격 main `292fb18`을 기준으로 개발한 제품은 `01f8587`이다. 기본 구현 `f431edb`에서 소유자가 연결한 근거를 위임받은 쓰기 키로 철회할 수 있던 경우를 재현했다. 후속 커밋에서 소유자 권한을 검사하고 민감정보 동의 철회 시 근거 위치가 남지 않도록 고쳤다. 공개 설치판은 v0.4.0이다. [사용 안내](docs/QUALIFICATION-READINESS.md), [코드와 검증 자료](verification/persistent-eligibility/README.md)

macOS에서 실제 개발 공고 판정은 44/70으로 유지됐다. 준비 상태가 정답과 일치한 합성 사례는 22/22였고 새 문구와 기한을 사용한 별도 합성 사례는 8/8이었다. 합성 DB 이전과 백업 복원, 이름을 지정한 stdio 클라이언트 두 번 연결, 공고 정정과 증빙 철회를 시험했다. 개발 wheel을 오프라인으로 새 환경에 설치하고 자격 기록을 저장한 뒤 다시 읽었다. 역사적 모델 응답은 새 요청 지문이 달라 재생하지 않았다. [합성 평가와 이관](benchmarks/qualification_readiness/README.md), [품질 게이트와 실행 환경](CONTRIBUTING.md)

## 2026년 12월 5일, v0.4.0 Public Alpha 공개

검증 커밋 `77006cb`와 병합 기준 `9c7f4a7`에서 확인한 자료로 제품 `2d0d301`을 태그했다. GitHub 사전 릴리스에서 첨부 16개를 다시 받아 게시 전 파일과 바이트 단위로 비교했다. macOS에서 신규 설치와 v0.3.3 업데이트를 실행했다. RC1의 합성 포트폴리오와 PDF 및 DOCX 8개, 기존 클라이언트의 권한과 철회 상태도 유지됐다. [공개 릴리스](https://github.com/jhchoi0309/Project-CHIRON/releases/tag/v0.4.0), [다운로드와 설치 증빙](verification/copilot-040/public-release/README.md)

## v0.4.0 공개 전 후보

RC1이 포함된 `main f1da208`에서 시작했다. 비교 입력은 `c6ba2ce`, 로컬 지원 준비 제품은 `2d0d301`이다. 공식 상세 URL로 시작해 자료와 근거를 확인한 뒤 지원자가 로컬에서 서류를 검토한다. 이 후보를 검증할 당시 공개 설치 대상은 v0.3.3이었다. [설치와 검토 범위](docs/RELEASE-0.4.0.md), [공식 채용 공고 검증](verification/copilot-040/final-client/README.md), [실제 장학 공고](verification/copilot-040/final-eligibility/README.md)

Mac 전체 회귀는 791개 중 788개 통과, Windows와 Linux 전용 3개 생략이었다. 기본 Core만 설치한 환경은 785개 중 731개 통과, 선택 의존성과 OS 전용 54개 생략이었다. Ubuntu, Windows, macOS에서 합성 지원 양식과 권한 회귀를 통과했다. 설치 ZIP과 wheel은 두 번 빌드해 바이트가 일치했고 키트 13개를 보존 후 다시 읽었다. [통합 PR #25](https://github.com/jhchoi0309/Project-CHIRON/pull/25), [제품 게이트](verification/copilot-040/final-release/local-gate-2d0d301.json), [운영체제별 시험](verification/copilot-040/final-release/native-2d0d301.json), [설치와 업데이트](verification/copilot-040/final-release/README.md)

## v0.4.0rc1 로컬 출시 후보

`main e32d92f`와 개발 제품 `7fe10d7`을 기준으로 준비와 재개를 단일 요청으로 연결했다. 공개 설치 대상은 v0.3.3이며 후보의 사용 범위와 제한은 별도로 기록한다. [후보 안내](docs/RELEASE-0.4.0rc1.md), [워크플로 비교](verification/copilot-040/workflow-study/README.md), [실제 공고의 최초 실패 지점](verification/copilot-040/real-eligibility/necessary-study/README.md)

제품 커밋은 `94a33c3`이며 통합 이력은 [PR #24](https://github.com/jhchoi0309/Project-CHIRON/pull/24)에서 확인할 수 있다. Mac 전체 회귀 782개 중 779개가 통과했고 다른 운영체제 전용 3개를 생략했다. 설치 ZIP과 wheel을 두 번 독립 빌드해 일치 여부를 확인하고 저장한 산출물 13개를 다시 읽었다. v0.3.3과 직전 개발판에서 각각 업데이트해 기존 권한과 개인 데이터를 대조했다. [로컬 회귀와 검사 분모](verification/copilot-040/rc1-packaging/local-gate-94a33c3.json), [배포 파일 지문](verification/copilot-040/rc1-packaging/identity.json), [개발판의 16개 테이블 및 지원 서류 보존](verification/copilot-040/rc1-packaging/upgrade-from-dev.json)

실제 개발 공고의 판정 일치는 44/70이고, 새 Work 모델 보완으로 달라진 판정은 0/70이었다. 지원 서류 과업은 합성 공고 두 건의 PDF·DOCX 16개와 문항 네 개를 다시 읽어 검증했다. [자격 비교](verification/copilot-040/real-eligibility/necessary-study/README.md), [자연어 요청과 문서 및 양식 검토](verification/copilot-040/workflow-study/README.md)

설치 후보의 첫 네이티브 검사에서는 Word 표 안의 문장을 검사기가 놓쳐 4개 DOCX의 근거 확인에 실패했다. 평가 코드를 고친 `b49cdf1`에서 같은 기준으로 다시 검사해 macOS 15, Windows 2025, Ubuntu 22.04 모두 통과했다. 로컬 전체 회귀는 783개 중 780개 통과, 다른 OS 전용 3개 생략이었다. [최초 실행](https://github.com/jhchoi0309/Project-CHIRON/actions/runs/47354123495), [세 운영체제 재검증](https://github.com/jhchoi0309/Project-CHIRON/actions/runs/47355251865), [근거를 삭제한 사본 검사](verification/copilot-040/rc1-packaging/table-readback.json)

## v0.4.0 Application Copilot 개발 체크포인트

개발 패키지의 제품 커밋은 `7fe10d7`이며 검증 기록을 포함한 통합 이력은 [PR #23](https://github.com/jhchoi0309/Project-CHIRON/pull/23)에서 확인할 수 있다. 개발 분기에서 팀 PR #21의 원본과 공통 기준을 독립 체크아웃하여 회귀 시험을 재현했다. 팀원이 작성한 평문 목록 복원은 원 커밋을 인용하고 새로운 모호성 반례를 검증한 뒤 개발판에 반영했다. 실제 장학 개발 공고 10건 중 구조 경고가 사라진 문서는 7건이다. [시험 실행과 원 작성자](verification/copilot-040/real-eligibility/outline.md), [공개 제품](docs/RELEASE-0.3.3.md)

v0.4.0 개발은 `main d4572c2`와 v0.3.3 제품 태그 `e215066`에서 시작했고, 공모전 브랜치 통합 뒤 [PR #22](https://github.com/jhchoi0309/Project-CHIRON/pull/22)의 병합 커밋 `3f3f651` 위에 복원했다. 개발 브랜치는 `develop/application-copilot-040`, 소스 버전은 `0.4.0.dev0`이다. 포트폴리오의 사실 확인, 채용 공고 판독, 직무별 서류 출력과 검증, 로컬 양식 재개 및 제출 전 확인을 연결했다. 기존 공모전용 build.5와 build.6은 별도 브랜치에서 보존한다.

Mac의 합성 두 직무에서 배정한 문항 4/4와 생성한 PDF 및 DOCX 16개를 대조했다. 전이 문항은 첫 실행에서 12/15였다. 잘못 연결한 전문 분야 두 건을 고친 뒤 같은 문항에서 14/15였고, 동의어로 표현한 적합 경험 한 건은 놓쳤다. 문서와 내부 링크, SVG에서 내보낸 Mermaid와 PNG의 일치, 개발 및 공개 패키지 안내 분기를 검사했다. 실제 기업에서의 자동 입력과 사람의 작업 시간은 미측정이다. 운영체제별 설치, 업데이트 및 브라우저 검사 결과는 해당 제품 커밋에서 얻은 영수증으로 추적한다. [평가 원본](verification/copilot-040/README.md), [전이 비교](benchmarks/career_matching/README.md), [사용 지침](docs/APPLICATION-COPILOT.md)

## v0.3.3 공모전 어댑터 이력 통합

통합 커밋 `b78edc5`는 당시 `main d4572c2`와 공모전 검증 기록 `e6a48b2`를 부모로 갖는다. 초기 어댑터 `548d1d8`, build.5 `0b8b5e7`, build.6 코드 `ddf76e2`를 원래 커밋으로 찾을 수 있다. 공개 제품은 태그 `v0.3.3`의 `e215066`이다. [빌더 검토와 측정 범위](docs/BUILDER.md)

## v0.3.3 공개 알파 게시

2026년 12월 2일 18시 44분 11초(KST)에 GitHub에 사전 릴리스가 게시됐다. 태그는 제품 `e215066`을 가리키고 [PR #19](https://github.com/jhchoi0309/Project-CHIRON/pull/19)의 병합 커밋은 `3392163`이다. GitHub 첨부 파일 10개의 크기와 SHA-256을 대조했고, 그중 설치 ZIP을 내려받아 macOS에서 새 설치와 업데이트를 확인했다. [게시 기록과 검사 범위](verification/v033/README.md)

## v0.3.3 공개 알파 배포 기준

배포 작업은 [PR #18](https://github.com/jhchoi0309/Project-CHIRON/pull/18)을 병합한 `b3b6546`에서 시작했다. 같은 파일 트리의 Mac 회귀 시험은 666개 중 664개 통과, Windows와 Linux 전용 2개 생략이었다. 이전 제품 `0310085`에서 얻은 [설치 및 업데이트 기록](verification/033/recovery/checkpoint-0310085/package.json)과 게시할 설치 파일은 커밋이 다르다. v0.3.3 ZIP의 `git_commit`은 공개 태그가 가리키는 커밋과 대조한다. [설치 안내와 미검증 범위](docs/RELEASE-0.3.3.md)

## 2026년 12월 2일, v0.3.3 소스와 원본 이력 병합

[PR #17](https://github.com/jhchoi0309/Project-CHIRON/pull/17)의 병합 커밋 [`ea25946`](https://github.com/jhchoi0309/Project-CHIRON/commit/ea25946e68e82bb57257cb3e238611a12dd9a7af)은 이전 `main`인 `9664890`과 보존 커밋 `cd2ab7d`를 잇는다. 이때 [PR #16](https://github.com/jhchoi0309/Project-CHIRON/pull/16)의 검토본 `503ede72`도 `main`의 이력에 들어왔다. `503ede72` 이후 병합 시점까지 추가된 파일은 번들 세 개, 복원 안내, 체크섬 목록과 검증 JSON 두 개다.

원본 `94fcca7`과 검토본 `503ede72`의 파일 트리는 `ba5ad2c`로 같다. 원래 커밋 ID로 비교하려면 [최종 번들](checkpoints/v0.3.3/README.md#복원)을 복원한다. GitHub에서 내려받은 세 번들의 SHA-256이 각각 일치했고, 최초 인계본을 별도 저장소에 복원해 `7a23d3e → 951d887 → 4a309ec` 이력과 Git 무결성을 확인했다. Windows와 Linux의 권한 시험 및 팀원 독립 평가는 [별도 검증 항목](verification/033/README.md#남은-검증)으로 남아 있다.

## 0.3.3 복원 및 로컬 품질 검사

Mac의 문서 폴더에 저장한 번들을 새 저장소에 복원해 `4a309ec`와 이전 두 커밋을 확인했다. 복원 시점의 전체 회귀, 패키지 재현, 데이터 이전, 권한, 네트워크 결과는 [복원 기록](verification/033/recovery/README.md)에 있다.

`508712a`에서 로컬 품질 게이트를 통과한 뒤 `develop/033-recovery-advancement`에 수집 규칙 복구, 검색, 문항별 경험 배정, 지급일별 조합과 기술 재심사 결과를 통합했다. 기준과 후보, 폐기한 실험과 미실행 항목을 [엔진별 결과](verification/033/README.md)에 기록했다.

통합 제품 `e30de53`의 Mac 개발 회귀는 666개 중 664개가 통과했고 다른 운영체제 전용 2개를 생략했다. wheel과 ZIP의 재현 빌드, 오프라인 설치, 이전 버전에서 데이터와 권한 보존까지 확인했다. [동일 커밋의 품질 검사](verification/033/recovery/README.md#통합-제품-검증)

검증 기록까지 담은 `0310085` 번들을 별도 저장소에 복원한 뒤 같은 회귀와 설치 검사를 다시 실행했다. 복원한 커밋과 트리, 패키지 해시, 문서와 민감정보 검사 결과는 [체크포인트 재검증](verification/033/recovery/README.md#체크포인트-재검증)에 모았다.

## v0.3.3 초기 개발 브랜치

v0.3.2의 제품 커밋은 `7a23d3e`, 검증 커밋은 `951d887`이다. 이 이력을 기준으로 `develop/033-intelligence`에서 실험했다. 원격 기준은 PR #15의 `9664890`이다. [평가 내역](verification/033/README.md)

## 0.3.2 통합 개발

기준 `9664890`은 PR #15의 병합 커밋이다. 독립 평가에서 사용할 `4766e26`과 이번 개발판을 구분해 보존한다. 설치 검증 대상은 `7a23d3e`이다. M1에서 624건 중 622건 통과, OS 전용 2건 생략, 실패 0건을 확인했다. 이 사이클의 코드와 실험은 `develop/032-engine-validation`에 모았다. [개발 결과와 미측정 항목](verification/032-next/README.md)

## 0.3.2rc1 저장소 복구

제품 `4766e26`과 검증 체크포인트 `153916f`를 별도 저장소에서 복원했다. 복구 기준은 원격 main `a757a39`다. Mac 전체 회귀는 593개 중 591개 통과, OS 전용 2개 생략이었다. [복구 파일 지문, 원격 전송 결과 및 재개 절차](verification/repository-recovery-032/README.md)

## 0.3.2rc1 빌더 공개 전 개발

공개 기준 제품은 `13a8d81`, 작업을 시작한 main은 `a757a39`, 이동 전 저장한 개발 체크포인트는 `e34817c`다. 부천장학재단 상세 수정은 `d351835`, 외부 기술 등록부까지 고정한 제품은 `4766e26`이다. 재개 후 M1 8GB에서 외부 파서, 한국어 검색, 문항별 경험과 주장 검증을 공개 또는 합성 입력으로 비교했다. 팀원이 보관한 독립 정답은 개발에서 제외했다. [영역별 결과와 남은 검증](verification/prebuilder-oss/README.md), [공개 빌더 계약](docs/BUILDER.md)

## v0.3.1 공개 알파

2026년 12월 2일 01:32 KST에 PR #11의 main `cc2b4fd`에서 `release/public-alpha-031` 작업을 시작했다. 기준 제품은 `5f52167`이다. 패키지 해시를 확정한 뒤 해당 커밋으로 Windows, Ubuntu 및 독립 공고 평가를 인계한다. [릴리스 안내](docs/RELEASE-0.3.1.md)

제품 후보는 `13a8d81`이다. 공식 알파 ZIP의 SHA-256은 `6b8b802837090bbd81e4117a5efafdcaf5f8169fdfdcda3bc8c481deda090735`이다. [품질 검사, 장비와 독립 평가 인수인계](verification/v031/README.md)

[PR #12](https://github.com/jhchoi0309/Project-CHIRON/pull/12)의 병합 커밋은 `10c349a`다. `v0.3.1`은 12월 2일 01:51 KST에 [GitHub Pre-release](https://github.com/jhchoi0309/Project-CHIRON/releases/tag/v0.3.1)로 공개됐다. [제품 태그 및 공개 파일 10개](verification/v031/github-publication.json)

게시 후 검증 커밋 `14b3144`에서 공개 파일 10개 재다운로드, 실제 Codex 신규 설치와 업데이트, 새 에이전트의 4분 32초 설치를 확인했다. 이 기록을 올리는 [PR #13](https://github.com/jhchoi0309/Project-CHIRON/pull/13)에서 병합 결과를 확인할 수 있다. 다음 담당자는 [Windows 및 Ubuntu 장비](docs/DEVICE-VERIFICATION.md)와 [봉인된 독립 평가](benchmarks/scholarship/PUBLIC-ALPHA-INDEPENDENT.md)를 진행한다.

## rc6 동결 검증 인수인계

제품은 `5f521673f6cac8a7c589b3e29e54101fb37fbc8b`, 준비 작업의 기준 main은 `b08e187`이다. 실장비 담당자는 격리 설치와 공식 게시판 수집을, 정답 담당자는 장학금 20건의 독립 채점을 맡는다. 둘 다 같은 제품을 사용한다. [검증 순서와 대기 항목](verification/rc6-validation/README.md)

검증 브랜치 `validation/rc6-frozen`의 `49175e9`에서 552개 중 550개가 통과했고 Linux 및 Windows 전용 2개를 생략했다. 116개 문서의 링크를 검사하고 새 Git 파일 41개의 민감정보 검사를 통과했다. [병합 전 검사 원본](verification/rc6-validation/integration-checks.json), [최종 병합 커밋과 원격 상태를 확인할 PR #11](https://github.com/jhchoi0309/Project-CHIRON/pull/11)

## rc6 문서 기반 자격 판정

기준 main은 PR #9의 `e03d2e6`이며 개발 브랜치는 `develop/document-grounded-reasoning`이다. 고정 제품은 `5f52167`, 장비 및 실험 검증 커밋은 `b3d570d`다. [PR #10](https://github.com/jhchoi0309/Project-CHIRON/pull/10)에서 최종 병합 커밋을 확인할 수 있다. 개발 표본 36개와 새 52개 판정, rc5 DB의 정정 및 철회, Mac 회귀 시험을 마쳤다. 다음 단계는 팀원 독립 20건과 Windows, Ubuntu 실기다. [제품 및 검증 기록](verification/v030rc6/README.md)

## rc5 자격 판단과 추천

작업 브랜치는 `develop/adaptive-eligibility`, 기준 main은 PR #8의 `890f2d9`, 고정 제품은 `a803006`이다. 실험과 장비 검증 커밋은 `16cf64e`이며 통합 상태와 최종 main 커밋은 [PR #9](https://github.com/jhchoi0309/Project-CHIRON/pull/9)에 기록한다. Mac의 제품 회귀 511건 중 509건이 통과했고 OS 전용 2건을 생략했다. 고정 rc4 소스와 같은 공고에서 누락을 재현한 뒤 조건의 완전성, 보완 요청, 사용자에게 물을 내용, 추천 분류를 수정했다. [후보 소스와 검증 자료](verification/v030rc5/README.md). 다음 실기 검증은 Ryzen에서의 공식 게시판 직접 수집, 팀원이 보관한 장학금 20건의 독립 채점이다.

## rc4 실장비 품질 게이트

고정 제품은 `1069369`, 최초 검증 기록은 `1e36bf7`이다. [PR #7](https://github.com/jhchoi0309/Project-CHIRON/pull/7)이 두 커밋을 `6903409`에서 main에 통합했다. 후속 작업 브랜치는 `integration/rc4-quality-gate`다. [PR #8](https://github.com/jhchoi0309/Project-CHIRON/pull/8)에 통합 대상 커밋과 실제 병합 상태가 남는다. 첫 검증 커밋 `dd08b26`에서 기존 회귀와 신규 검사를 합쳐 486개 중 484개 통과, OS 전용 2개 생략을 확인했다. [병합 전 검사 원본](verification/rc4-quality/integration-checks.json) 검증 도구와 문서만 바뀌었고 제품 버전은 rc4다.

다음 세션에서는 Windows 데스크톱에서 등록 게시판 한 곳을 끝까지 수집하고, 팀원이 잠근 조건으로 독립 공고 20건을 채점한다. [이번 변경과 원자료](verification/rc4-quality/README.md), [장비별 실행 요청](docs/DEVICE-VERIFICATION.md), [상시 병합 규정](CONTRIBUTING.md)

## rc4 인수인계

기준 제품은 4d47b02, 기준 검증은 2981e21입니다. 개발 브랜치는 develop/post-rc3-intelligence입니다. 팀 독립 정답은 담당자가 보관합니다. 원문 수집이 차단된 Mac의 결과는 Windows 재검증 대상입니다. [커밋, 시험과 미완료 항목](verification/v030rc4/README.md)

## v0.3.0rc3 로컬 작업

개발 브랜치는 `develop/eligibility-recommendation`입니다. 이전 릴리스 태그의 소스는 `3a542a6`이고 게시 검증까지 합친 출발점은 `0cf8cb8`입니다. 원격에 공개된 설치 버전은 rc2입니다. rc3의 입력 지문, 시험 결과 및 미실행 항목은 [후보 검증 기록](verification/v030rc3/README.md)에 모읍니다. 독립 정답 20건은 팀원이 보관합니다.

현재 설치 통합은 [v0.3.0rc2 릴리스](docs/RELEASE-0.3.0rc2.md)와 [설치 절차](docs/AGENT-INSTALL.md)에서 이어갑니다. 이전 v0.3.0rc1의 제품 커밋은 `6ac0df6`, 검증 기록 커밋은 `fa735cc`입니다. [rc1 원본](verification/v030rc1/README.md)

v0.2.2rc2 실장비 검증의 고정 소스는 `0c9a6a15eb250beec8d815efc9e9e1ddac21fd3b`입니다. GitHub의 개발 이력에는 이 커밋과 그 뒤의 문서 및 시험 기록이 함께 있습니다. 장비 결과를 비교할 때는 이 커밋과 ZIP의 SHA-256을 맞추세요. [키트 해시와 M1 측정](verification/rc2/README.md), [Windows 데스크톱의 다음 시험](docs/DEVICE-VERIFICATION.md)

v0.2.2rc2의 재개 지점은 [v0.2.2rc2 검증 보고서](docs/RELEASE-0.2.2rc2.md)와 [재현 명령](ONBOARDING.md)입니다. v0.2.1rc1의 기준 커밋은 `1540673`입니다. 아래 내용은 v0.2.0의 개발 이력입니다. [이전 기준 실측](benchmarks/operational/BASELINE.md)

2026년 11월 28일에 개발을 잠시 멈춘 커밋은 `f522775`입니다. 당시 별도로 전달한 체크포인트 ZIP의 `CHECKPOINT-MANIFEST.json`에 그 시점의 파일별 SHA-256이 있습니다. 이후 완성한 RC의 설치 방법, 최종 테스트 수와 남은 운영 검증은 [릴리스 보고서](docs/RELEASE-0.2.0rc1.md)에 있습니다.

## 당시 저장한 결과

- macOS arm64에서 Python 3.14.7과 MCP SDK로 전체 171개 테스트를 실행해 171개 통과했습니다. Python 3.12.16 표준 라이브러리 환경은 168개 통과, 선택 SDK 검사 3개 건너뜀, 실패 0개였습니다.
- 공식 대학 목록 및 상세에서 확보한 112개 공고를 새 DB에서 검색할 수 있습니다. 로컬 `data/rc1/public.sqlite3`에는 기존 106건과 이번 112건을 합친 고유 공고 218건이 있습니다. 이동용 ZIP에는 공개 평가 자료와 재현 코드만 들어 있습니다.
- 예약 수집, 구조 변경 진단, 독립 검증에 성공한 규칙의 자동 교체, 후속 재수집과 롤백을 합성 게시판에서 확인했습니다. [실행 방법](docs/collection-jobs.md)
- 대학 후보 161곳, 실제 공고 제목과 게시일 대조 22개교, 엔진 직접 HTTPS 상세 확인 0개교입니다. 신규 4개교 독립 평가의 검증 통과는 1곳입니다. 마감 판독과 교외 수집 상태의 분모는 [검증 보고서](docs/RELEASE-0.2.0rc1.md)에 있습니다.

## 재개 후 처리한 항목

린트 2건을 수정하고 ZIP 검증기를 추가했습니다. 두 독립 빌드와 새 가상환경의 설치를 확인했습니다. 최종 ZIP의 공개 표본으로 218건을 재현합니다. 직접 HTTPS와 REST 소켓은 운영 검증 대상으로 남아 있습니다.

## 이동 후 바로 실행

```sh
python run_chiron.py demo-collection
python benchmarks/fieldwork/replay.py --include-legacy --data-dir data/public-sample
python run_chiron.py --data-dir data/public-sample search --keyword 장학 --limit 5
python -m unittest discover -s tests -t .
```

### v0.3.0rc3 단계별 재개 위치

| 단계 | 보존한 결과와 남은 일 |
| --- | --- |
| 0 기준선 | rc2 태그 전체 시험과 공고 ID/URL 218쌍 지문 확보 |
| 1 후보와 순위 | DB 후보 6개부터 관련도 0점 장학금 1개의 MCP 반환까지 추적. 신규 정답 순위 평가는 대기 |
| 2 의미와 시간 | 20개 조건, 7개 시간 역할, 프로그램별 범위와 표의 근거 시험 |
| 3 보완 추출 | 명시적 MCP 읽기와 로컬 승인 저장, 문서 변경 시 이전 제안 거절 |
| 4 평가 | 합성 개발 비교와 팀 보관 독립 평가 분리. 같은 입력 바이트로 예측과 SHA-256 생성 |
| 5 공고 확보 | 공고 33건의 수동 검토와 실제 본문 11건의 자동 판독을 별도 기록. 내장 직접 HTTPS는 실패 |
| 6 사용자 흐름 | 합성 프로필의 자격 확인, 서류, 지원서, 준비 일정, 클라이언트 권한 시험 |
| 7 패키징 | 로컬 후보와 배포용 합성 표본, 정확한 제품 커밋을 사용하는 장비별 검증 |

[버전별 증거와 검증 상태](verification/v030rc3/README.md)


최종 로컬 제품은 `4d47b02`입니다. 새 설치에서 회귀 442개 통과, OS 전용 2개 생략, 실패 0개를 확인했습니다. 독립 정답 20건, 상용 모델 비교와 Windows 내장 HTTPS 검증은 재개할 작업입니다. [제품과 산출물](docs/RELEASE-0.3.0rc3.md)
