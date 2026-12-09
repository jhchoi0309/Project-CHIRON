# PROJECT CHIRON

**v0.4.0 Public Alpha | Local-first Career Intelligence**

[v0.4.2.dev0 개발판](docs/RELEASE-0.4.2.dev0.md)은 자격 기록의 판정 시각과 공고 본문 검토 경로를 시험하는 버전입니다. 기본 설치 대상은 공개판 v0.4.0입니다.

개발판에서 모델이 공고의 자격 조건을 제안하고 원문과 대조하는 실험을 했습니다. 튜닝 260쌍의 판정은 그대로였습니다. 검토 중인 조건을 근거로 자동 탈락시키지 않습니다. [실험 결과와 한계](verification/semantic-042/README.md)

v0.4.1rc2는 운영체제별 설치와 복원 수정을 반영한 출시 후보입니다. 일반 설치와 업데이트는 공개판 v0.4.0을 사용합니다. [후보 설치와 복원](docs/RELEASE-0.4.1rc2.md)

제품 개발과 팀 협업의 기준 브랜치는 `main`입니다. 장학 자격의 실험용 거절 정책은 기본 설정에서 꺼져 있습니다. 공모전용 `bemyagent-v040-candidate`는 동결 상태입니다. [개발 현황](docs/CURRENT_STATE.md), [12월 6일 팀 인수인계](docs/handoffs/2026-12-06-eligibility.md)

PROJECT CHIRON(Autonomous Career Intelligence System)은 대학생과 취업 준비생이 공고의 공식 근거를 확인하고 지원을 준비하는 개인용 AI 도구입니다. 승인한 AI 클라이언트에서 같은 로컬 커리어 메모리를 이어 쓸 수 있습니다. 첫 사용 사례는 장학금, 생활비 지원, 교내 근로의 자격 확인입니다.

공개 설치본에는 연결을 시험할 합성 공고 한 건이 들어 있습니다. 실제 지원 기회를 찾으려면 공식 게시판을 갱신한 뒤 조회 시각, 원문과 확인하지 못한 조건을 함께 보세요. [알파 릴리스와 검증 한계](docs/RELEASE-0.4.0.md)

개발 소스에서는 “지금 지원할 수 있는 장학금을 찾아 줘”라고 요청하면 공식 접수 기간과 내 필수 자격이 함께 확인된 공고를 찾습니다. 학과 추천처럼 준비할 조건이 남았다면 “조건부로 지원 가능한 공고를 보여 줘”라고 요청하세요. [개발판 자격 준비 사용법](docs/QUALIFICATION-READINESS.md)

## 기업별 지원 서류 준비하기

저장한 공식 공고로 지원을 시작하면 자격 판정에 사용한 공고 판본과 아직 확인해야 할 조건을 볼 수 있습니다. 지원자가 적어 둔 메모는 후속 확인을 위해 보관합니다. 근거가 부족한 조건이 남으면 서류를 작성해도 제출 준비 상태는 보류됩니다. [공고 판독과 자격 상태](docs/modules/eligibility-algorithm.md)

공통 이력서와 증빙을 한 번 등록하고 사용할 사실을 확인한 뒤, 승인한 로컬 AI에 기업의 공식 상세 공고 URL과 “지원 서류 준비해 줘”를 보내세요. 공식 본문을 읽을 수 없으면 직접 확인한 공고문을 지정할 수 있습니다. 이력서, 자기소개서, 경험 및 직무기술서, 포트폴리오가 PDF와 DOCX로 만들어집니다. 로컬 검토 화면에서 회사명, 직무, 근거와 파일을 확인한 뒤 실제 채용 사이트 입력과 제출은 직접 진행합니다. 실제 사용자의 시간 절감과 독립 평가의 적격 재현율은 미측정입니다. [내 포트폴리오로 시작하기](docs/OWNER-APPLICATION-PILOT.md), [지원 준비 가이드](docs/APPLICATION-COPILOT.md), [양식 시험 범위](docs/ATS-COMPATIBILITY.md)

## 내 AI에 설치

파일과 터미널을 사용할 수 있는 AI 에이전트에 다음 메시지를 보내세요.

```text
https://github.com/jhchoi0309/Project-CHIRON

이 저장소의 CHIRON 스킬과 MCP를 설치하고 현재 사용 중인 AI에 연결해 줘. 정상 작동 여부까지 확인해 줘.
```

이미 설치한 경우에는 같은 링크와 함께 “CHIRON을 v0.4.0으로 업데이트하고 기존 개인 데이터와 설정을 보존해 줘”라고 요청하세요. 배포 버전은 GitHub의 `v0.4.0` 태그로 지정합니다. GitHub에서 Public Alpha는 Pre-release로 표시합니다. [업데이트와 복구](docs/UPDATE-AND-UNINSTALL.md)

**English:** “Install the CHIRON skill and MCP from this repository. Configure it for my current AI client and verify that it works.” [English installation](docs/installation/EN.md)

에이전트는 설치할 버전과 현재 앱을 확인하고 그 앱에 필요한 설정을 보여 줍니다. 설치가 끝나면 한글로 장학 공고를 검색하고 같은 공고의 상세와 근거를 확인합니다. 앱에서 재시작이나 로컬 도구 사용 승인을 요청할 수 있습니다. 에이전트는 공식 GitHub Releases에서 해당 버전의 설치 ZIP을 받아 검증합니다. 오프라인에서는 별도로 받은 공개용 ZIP과 SHA-256으로 시작할 수 있습니다. 전체 공고 표본을 포함한 개발 검증 키트는 따로 관리합니다. [공식 다운로드](https://github.com/jhchoi0309/Project-CHIRON/releases/tag/v0.4.0), [공개 알파 안내](docs/RELEASE-0.4.0.md), [설치 절차](docs/AGENT-INSTALL.md)

| 사용 환경 | 연결 경로 |
| --- | --- |
| Codex, Claude Code, Gemini CLI | 에이전트가 해당 앱 하나에 로컬 MCP와 스킬을 등록합니다. Gemini CLI는 사용 계정의 지원 범위를 확인합니다. |
| Google Antigravity | Antigravity 앱, IDE 또는 CLI에 맞는 플러그인이나 로컬 MCP 설정을 선택합니다. 실제 앱 호출 결과는 별도 기록합니다. |
| ChatGPT Desktop 또는 Work, Claude Desktop | 지원되는 로컬 플러그인 또는 Claude Desktop 확장 파일을 엽니다. 로그인과 설치 승인은 해당 앱에서 진행합니다. |
| 웹과 모바일 대화 | 로컬 파일 실행 권한이 있는 에이전트나 지원되는 원격 연결이 필요합니다. |

Windows, macOS, Linux용 진입점을 제공합니다. 실기 검증 결과는 운영체제와 앱별로 확인하세요. [한국어 설치](docs/INSTALLATION.md), [앱별 조건](docs/NATIVE-AI-CONNECTION.md), [실기 검증표](docs/TESTING-MATRIX.md)

## 설치한 뒤 물어보기

- “CHIRON에서 장학 공고를 하나 찾아줘. 시험 예시인지 실제 공고인지 알려 주고, 실제 공고라면 공식 원문과 확인 시각도 보여줘.”
- “이 장학금의 필수 자격과 우대 조건을 구분하고, 근거가 빠진 조건을 알려줘.”
- 개인 모드를 승인한 뒤 “내가 확인한 경험으로 이 공고의 지원서에 쓸 소재를 정리해 줘.”

공개 배포본의 첫 검색은 ‘[합성 예시] 장학금 검색 연습’ 한 건으로 시험합니다. 예시 주소는 example.org이며 공식 출처, 실제 지원 자격과 지급액은 미확인입니다. 과거 관측 218건은 팀의 전체 검증 키트에 따로 보존합니다. 오늘도 신청할 수 있는지는 해당 공고의 모집 기간과 최근 원문 확인 상태를 함께 살펴야 합니다. Scholarship Mode에서는 장학금, 생활비 지원, 교내 근로의 자격과 근거를 대조합니다. [장학금 시연](docs/SCHOLARSHIP-MVP.md), [수집과 근거](docs/LIVE-COLLECTION.md)

## 내 기록은 어디에 남나요?

같은 운영체제 계정에서 허용한 앱들은 한 CHIRON Core와 한 데이터 폴더를 사용합니다. 공개 공고와 개인 기록은 별개의 SQLite 파일에 보관합니다. 프로필, 작업 상태와 인수인계는 JSON, Markdown과 JSONL로 내보낼 수 있습니다. 앱마다 개인 자료 읽기 또는 쓰기를 따로 허용합니다. 모델에 돌려준 정보에는 그 AI 서비스의 데이터 처리 정책이 적용됩니다. [저장소와 백업](docs/LOCAL-MEMORY.md), [보안](SECURITY.md)

## 공모전용 Docker 이미지

[12월 8일 22시 04분 검수 기록](docs/handoffs/2026-12-08-bemyagent-2204.md)에서 0.4.2와 0.4.0의 공모전 전용 후보, 장학금 에이전트의 상태를 구분했습니다.

12월 8일 21:03 KST에 공모전 제출 페이지에서 기획서와 선택 자료인 권리 증빙 PDF를 확인했습니다. 필수 항목은 3개 중 1개가 등록됐고 시연 영상 링크와 운영 엔드포인트는 비어 있었습니다. [두 후보의 검수와 배포 기록](docs/handoffs/2026-12-08-bemyagent.md)

v0.4.0 빌더 후보는 `deploy/be-my-agent/Dockerfile.v040`으로 공개 wheel을 설치합니다. 합성 포트폴리오로 두 직무의 지원 초안과 검토 결과를 제공합니다. 루트 Dockerfile은 기존 v0.3.3 복원에 사용합니다. [빌더 후보와 운영 검증 상태](docs/BUILDER.md)

이전 공개판 v0.3.3은 장학금 자격 판정에서 정정된 조건을 반영하고, 게시판 수집 규칙을 복구한 뒤 마감 근거가 사라졌는지 다시 확인합니다. 지원서를 준비할 때에는 문항의 주제와 경험을 대조하고, 지원금 조합은 지급일과 참석 일정까지 고려합니다. 과거 개발 커밋은 [Git 번들](checkpoints/v0.3.3/README.md)로 복원할 수 있습니다. [v0.3.3 엔진별 실험](verification/033/README.md), [v0.3.2 기준 실험](verification/032-next/README.md)

## 개발판에서 학과 추천과 수혜 이력 확인하기

개발 소스에서는 이수한 직무교육과 이전 장학금을 개인 기기에 기록해 다음 공고에 다시 쓸 수 있습니다. 학과 추천이 필수인 공고를 찾으면 추천을 받기 전과 받은 뒤의 자격을 구분합니다. 공개 v0.4.0 설치 안내는 위와 같습니다. [개발판 자격 기록 사용법](docs/QUALIFICATION-READINESS.md)

## 개발과 검증

v0.4.0은 macOS에서 GitHub 배포본으로 신규 설치와 업데이트를 확인했습니다. Work에서 공식 채용 공고 URL과 짧은 요청만으로 지원 서류 준비 도구를 선택했습니다. Windows, Ubuntu, macOS의 GitHub 실행기에서는 합성 채용 양식을 검증했습니다. 개인 Windows 및 Ubuntu 장비의 실제 AI 앱 조합, 실제 채용 사이트 입력과 사용자 시간 절감은 미검증입니다. [다운로드본 검증](verification/copilot-040/public-release/README.md), [Work의 자연어 요청](verification/copilot-040/final-client/README.md), [장비별 검증 범위](docs/DEVICE-VERIFICATION.md)

v0.3.3 개발 평가에서는 같은 입력과 저장된 모델 응답을 사용했을 때 찾아낸 적격 사례가 5/12에서 10/12로 늘었고, 다른 개발 표본에서는 6/10이었습니다. v0.4.0 실제 장학 개발 공고의 정답에는 적격 사례가 없어 이 표본의 적격 재현율을 계산할 수 없습니다. 팀원이 보관하는 독립 평가 20건은 별도로 관리합니다. [평가 범위와 한계](BENCHMARK.md)

![공고 수집과 개인 메모리의 데이터 흐름](docs/architecture/system.svg)

핵심 엔진은 수집, 원문 근거, 자격 평가, 개인 메모리와 지원 준비를 담당합니다. 공개 공고 조회는 로컬 stdio와 선택형 HTTP에서 제공합니다. 지원 서류 준비와 윤문은 소유자가 승인한 로컬 stdio 클라이언트에서 실행합니다. 설치, 복구와 제거는 운영 코드에서 분리했습니다. [구조와 모듈 그림](ARCHITECTURE.md), [업데이트와 제거](docs/UPDATE-AND-UNINSTALL.md), [개발자 온보딩](ONBOARDING.md), [기여 안내](CONTRIBUTING.md), [로드맵](ROADMAP.md)

외부 구성요소와 공고 자료에는 각 출처의 이용 조건이 적용됩니다. 저장소에는 프로젝트 전체에 대한 공개 소프트웨어 라이선스가 명시돼 있지 않습니다. [권리와 재배포 범위](THIRD_PARTY_LICENSES.md)
