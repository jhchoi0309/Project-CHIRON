# PROJECT CHIRON 아키텍처

## 공개 HTTP 도구와 로컬 설치의 경계

`create_app`에서 공모전용 `public_profile`을 지정하면 공개 HTTP 경로에서만 해당 도구와 결과 스키마를 등록한다. 개인 HTTP 경로에는 프로필을 전달하지 않는다. 기본 stdio와 HTTP에는 기존 도구를 제공한다. [공모전 후보별 범위](docs/BRANCH-INVENTORY.md)

## 12월 6일 개발판의 자격 근거 처리

M04와 M05는 수집한 문서 전체를 로컬에서 읽고 제목, 본문 행, 상위 항목과 표 위치를 연결한다. 연구 실행기가 `chiron.document-review/1`을 요청할 때만 검토용 후보를 만든다. M07은 공고 식별자, 원문과 판본, 인용 위치, 개별 조건의 뜻을 다시 대조한다. 검토 결과는 항상 부분 상태이며 필수 조건식으로 저장되지 않는다. M08은 기존 판정 경로에서 M09의 자격 기록을 판정 시점에 맞춰 사용한다. M17은 검토할 수 있는 공고와 실제로 판정한 결과를 구분해 센다. [문서 구조](docs/modules/document-structure.md), [검증 계약](docs/modules/evidence-algorithm.md), [판정 시점](docs/modules/eligibility-algorithm.md)

[오프라인 연구 실행기](scripts/research_semantic.py)는 고정한 평문으로 검토 요청을 재구성하고 저장 응답을 읽는다. M07은 문장에 적힌 사실과 발행자가 명시한 논리 관계를 따로 확인한다. M08은 판정 시점의 프로필과 개별 조건을 비교한다. 공고 DB, 기본 판정과 MCP에는 연구 결과를 쓰지 않는다. [세 경로의 비교](verification/semantic-042/README.md)

## 기본 판정과 연구용 거절 증명

M08의 `eligibility`와 준비 상태의 `assess_readiness`는 `rejection_policy="off"`로 동작한다. 호출자가 `publisher_proof`를 선택하면 공고 전체 조건식이 성립할 수 없음을 검증한다. `scoped_necessity`는 이에 더해 모든 신청자에게 해당 조항이 개별적으로 필수이고 면제와 대체가 허용되지 않는다는 발행자 문구를 확인한다. 국소 증명은 미충족 조항의 공식 URL, 판본과 인용 위치를 현재 유효한 자격 기록에 연결한다. [판정 진입점](src/chiron/matching.py), [국소 증명 구현](src/chiron/scoped_necessity.py)

수집기의 `capture_necessity` 기본값은 `False`다. 별도 연구 경로에서 구조화한 AND, OR, NOT과 예외의 적용 대상은 읽기 전용으로 검토한다. 확인할 수 있는 근거가 없으면 추가 확인을 반환하며, 연구 결과를 공고의 필수 조건식에 자동으로 반영하지 않는다. [구조 검증기](src/chiron/research_relations.py), [원문 범위와 반례](verification/scoped-eligibility/relations/README.md)

## 접수 기간, 준비 상태와 개인 정보

공고 조회 시 시작과 마감의 순서를 같은 모집 범위에서 확인한다. 두 날짜가 뒤집히면 원문 인용은 남겨 두고 추천과 준비 일정에서 확정 마감을 보류한다. 시간대가 다른 시각은 절대시각으로 대조한다. [시간 순서 반례](verification/final-041/temporal/README.md), [접수 판정](src/chiron/matching.py)

준비 상태별 추천은 M08의 자격 판정과 M12의 공식 접수 기간을 따로 계산한다. 사용자가 지금 접수할 기회를 요청하면 기간을 확인한 뒤 그룹별 개수 제한과 순위를 적용한다. 개별 공고 조회도 같은 접수 기준을 사용한다. [추천 구현](src/chiron/readiness_recommendations.py), [공고별 출력 계약](docs/modules/opportunity-readiness.schema.json)

공식 상세 URL에서 읽은 채용 조건은 로컬 검토 화면에 공고 출처와 함께 표시한다. 준비한 파일과 실제 첨부 요건을 각각 확인할 수 있다. 지원서 윤문에는 승인된 클라이언트의 설치 목록과 해당 문서에 허용한 구절을 사용한다. [로컬 검토 경로](src/chiron/application_workflow.py), [편집 권한](docs/ADAPTIVE-WRITING.md)

개인 stdio 클라이언트의 서류 준비 요청은 CLI와 같은 워크플로를 거친다. 현재 자격 정보는 로컬에서 비교하고, 포트폴리오 인용을 모델에 전달할 때는 별도의 윤문 권한을 검사한다. [클라이언트 권한](docs/LOCAL-MEMORY.md#지원-준비-권한), [워크플로 구현](src/chiron/application_workflow.py)

## 개발판의 자격 기록과 공고별 준비 상태

M09는 개인 DB에 자격 기록의 버전과 적용 학기, 유효기간을 보관한다. M08은 현재 공식 근거의 지문을 대조하고 M09에서 필요한 사실을 가져와 필수 조건을 판단한다. 준비 상태에는 해당 사용자와 공고, 원문 판본, 지원서와 조건 ID가 연결된다. M10과 M11은 결과를 상태별로 제시하고, M12의 금액 근거와 M15의 일정은 각각 비교와 준비 순서에 사용한다. M13은 저장된 공고를 다시 분석할 때 현재 상태를 읽는다. [입력부터 재판정까지](docs/QUALIFICATION-READINESS.md), [판정과 개인 저장소 연결](src/chiron/qualification_service.py)

## v0.4.0 기업별 지원 준비

기업별 지원 작업은 저장된 공고의 버전과 공식 URL, 필드별 인용을 묶어 M05와 M08에 넘긴다. 소유자가 선택한 자격 정보는 로컬 M09에서 판정에 필요한 범위만 읽는다. 문서의 원문, 인용 위치와 요건 트리 중 하나라도 검증할 수 없으면 M07이 보류 사유를 남긴다. 사용자의 메모는 다음에 확인할 내용을 보존하며 판정 상태를 바꾸지 않는다. [공고와 지원 작업 연결](src/chiron/job_application.py), [증명 경계](docs/modules/evidence-algorithm.md), [사용자 데이터](docs/LOCAL-MEMORY.md)

공식 공고와 요구 사항을 읽는 경로는 사용자 메모리를 필요로 하지 않는다. 사용자는 로컬에서 자료를 등록하고 원문과 대조한 사실을 확인한다. 기업별 지원 작업은 해당 공고의 판본, 선택한 경험, 출력 서류와 양식 검토 상태를 함께 관리한다. 마지막 단계에서 지원자가 실제 제출을 확인한다. [구조도 원본](docs/architecture/system.svg), [엔진별 역할](docs/modules/application-copilot.md), [로컬 CLI](docs/APPLICATION-COPILOT.md)

## v0.3.3 실행 경로

수집기는 공식 게시판의 다음 페이지와 상세 글 식별자를 검증한다. 복구한 규칙으로 같은 글을 다시 읽었을 때 이전에 확인한 마감 근거가 모두 사라지면, 활성화 이력을 확인해 종전 규칙을 복원하고 작업을 보류한다. 군산대 전기공학과의 번호형 목록에서는 이동 경로를 검증했다. 홈페이지 메뉴에서 들어간 목록은 다음 페이지의 문맥을 확인할 수 없어 자동 등록을 멈췄다. [수집과 복구](docs/modules/collection-engine.md)

경량 검색은 고정 참조 문맥을 재사용한다. BGE-M3를 선택적으로 쓰는 방식은 비교 실험에서 평가했다. 개인 서비스는 문항이 주제를 명시하면 지원자에게 확인된 경험에서 해당 주제를 찾고, 별도의 근거로 개인 성과와 팀 성과를 구분한다. 한글 명사로 시작하는 일부 문형에만 주제 확인을 적용한다. [검색 실험](verification/033/retrieval/followup/README.md), [지원서 문항의 근거 범위](verification/033/career/topic-grounding/README.md)

M16은 권고 개정과 운영자의 재심사 기록을 대조해 이전 평가를 재사용할지 결정한다. M17은 알고리즘별로 같은 입력에서 나온 관측 쌍을 대조하고, 회귀 검사 모드에서 오답으로 바뀐 사례나 사라진 관측이 있으면 실패를 반환한다. [후보 재심사](verification/033/technology/review-cycle.md), [회귀 검사](verification/033/continuous/regression/README.md), [구조도](docs/architecture/system.svg)

CHIRON은 공고와 개인 기록을 사용자 컴퓨터의 서로 다른 SQLite 파일에 보관합니다. 같은 OS 사용자가 Codex에서 경험을 등록하고 다른 승인된 AI 클라이언트에서 그 기록을 읽을 수 있습니다. 각 클라이언트가 실행하는 MCP 서버 프로세스는 달라도 서비스 코드와 데이터 경로는 같습니다. 기록의 기준 원본은 로컬 SQLite입니다. [공용 저장소 ADR](docs/decisions/0005-shared-local-memory.md), [파일 형식과 인수인계](docs/LOCAL-MEMORY.md)

로컬 빌더 어댑터는 공개 조회 7개만 제공하며 MCP와 같은 서비스 함수를 사용합니다. 수집, 문서 해석, 추천과 외부 라이브러리의 비교 시험에는 공개 원문이나 합성 입력을 제공합니다. 개인 자료는 클라이언트 권한을 확인한 서비스에서 읽습니다. [빌더 호출 계약](docs/BUILDER.md), [기술별 실험](verification/prebuilder-oss/README.md)

## 공개 어댑터와 개인 근거의 처리 경계

공개 JSON 어댑터와 MCP가 같은 입력 스키마를 검사한다. 지원서 조회 시점에는 승인 당시의 경험 버전을 현재 메모리와 대조한다. 수집 실패는 공개 DB의 평가 대기열에 남고, 운영자가 `skill-monitor`를 실행하면 검토한 후보와 고정 표본을 비교한다. 평가 기록과 운영 승인 상태를 따로 저장한다. [빌더 검증](docs/BUILDER.md), [개인 근거](docs/modules/personal-intelligence-algorithms.md), [후보 레지스트리](SKILL_REGISTRY.md)

## 공개 공고에서 개인의 지원 판단까지

![공개 제품의 수집, 저장, 접근 권한, 개인 지원 판단 및 별도 독립 채점 경로](docs/architecture/system.svg)

| 경로 | 요청을 처리하는 곳 | 사용자에게 돌아오는 정보 |
|---|---|---|
| 실제 수집 | `refresh-public`이 서울대 지구환경과학부 게시판에서 robots 정책을 확인한 뒤 목록 한 페이지와 상세 최대 세 건을 요청한다. 이 초기 수집 명령의 첨부 요청 한도는 0이다. | 출처, 확인 시각, 수집 상태와 첫 실패 지점. 목록을 열지 못하면 게시물 수는 미확인이다. [수집 계약](docs/modules/collection-engine.md) |
| 기존 공개 MCP | 인하대 및 교외 공고의 어댑터가 공개 응답을 출처별 관측과 근거로 변환한다. 보관 자료를 재생한 경우 해당 방식이 이력에 남는다. | 저장된 공고와 마지막으로 확인한 범위. 직접 HTTPS 조회와 외부 MCP 관측은 각각 집계한다. [출처 및 수집 경계](docs/decisions/0002-collection-engine.md) |
| 공개 질의 | stdio와 Streamable HTTP는 `create_mcp()`에서 등록한 같은 공개 도구를 쓴다. loopback REST는 WSGI 진입점에서 서비스를 호출한다. | 공고, 근거, 정정 이력, 출처 상태. 공개 질의 경로는 개인 DB를 열지 않는다. [원격 MCP](docs/REMOTE-MCP.md), [REST 및 공통 계약](docs/modules/interfaces.md) |
| 개인 요청 | 로컬에서는 클라이언트 권한을 검사한다. 별도 구성한 원격 개인 경로는 요청마다 토큰과 scope를 확인한다. 자격 엔진에서 공고 조건을 승인된 사용자의 값과 대조한다. | 적격, 부적격, 추가 확인 또는 근거 충돌에 해당하는 사유, 확인할 정보, 연결한 원문. 지원서 준비에는 확인된 경험과 문항을 연결한다. [자격 판정](docs/modules/eligibility-algorithm.md), [접근 경계](docs/AUTHENTICATION.md) |

### 공고 조건을 다시 검증하는 시점

문서 파서는 표제, 목록 항목과 표의 위치를 읽습니다. 원문에서 확인한 연산과 적용 범위가 맞으면 M05가 조건을 구조화합니다. M07은 공고 ID, 문서 지문, 인용 위치와 목록의 끝을 대조합니다. 소속 프로그램이 다르거나 필수 첨부를 확보하지 못하면 전체 조건의 완전성은 미확인으로 남습니다. 원문을 고친 후에는 새 문서 버전에 연결된 근거로 판정하고 이전 관측은 이력에서 조회합니다. [문서 구조](docs/modules/document-structure.md), [근거 검증](docs/modules/evidence-algorithm.md)

모델은 공식 공고의 해석 후보를 제안할 수 있습니다. 제품이 원문의 연산, 항목과 근거를 확인한 경우에만 제안이 개인 판정에 쓰입니다. 공개 원문을 모델에 전달하는 경로에는 사용자 프로필이 필요하지 않습니다. 반대로 승인된 개인 도구가 기록 일부를 AI에 반환하면 연결한 서비스가 그 내용을 처리할 수 있습니다. [추출 계약](benchmarks/scholarship/EXTRACTION-CONTRACT.md), [개인정보 경계](SECURITY.md)

### 사용자 런타임과 평가 환경

- **설치와 갱신.** 에이전트는 설치 스킬을 통해 요청한 앱 하나를 선택합니다. 설치 관리자가 런타임과 등록 정보를 갱신하며, 다시 설치하거나 앱을 추가할 때에도 같은 데이터 경로를 사용합니다. 공개 패키지의 합성 공고와 내부 QA의 218건을 별도 배포물로 관리합니다. [설치와 배포](docs/modules/distribution.md)
- **수집 운영.** 수집 규칙의 생성, 시험, 활성화와 롤백은 출처별로 기록합니다. 운영자 CLI가 범위를 관리하고, 작업 종료 시 수집 결과와 체크포인트가 같은 트랜잭션에 반영됩니다. M16의 외부 기술 탐색은 운영자가 활성화한 경우 공개 기술 메타데이터를 읽어 후보로 제시합니다. [발견과 복구](docs/modules/discovery-and-recovery-algorithms.md), [외부 기술 검토](docs/skills-v02.md)
- **M17 독립 평가.** 제품 설치와 분리한 임시 환경에서 공고, 첨부와 합성 프로필을 고정합니다. 예측 담당자는 정답 지문만 받아 예측을 봉인하고, 별도의 정답 담당자가 이를 채점합니다. 실험에는 개인 Career Memory가 필요하지 않습니다. [평가 방법](benchmarks/scholarship/README.md)
- **구현과 검증의 범위.** M01~M17은 한 모듈러 모놀리스 안의 책임 단위와 개발 도구입니다. Scholarship Mode가 먼저 사용하며 향후 인턴십과 채용, 교외 활동으로 지원 과정을 넓힙니다. OS 설치, 프로토콜, 실제 AI 연결과 자연어 도구 선택은 별도 시험입니다. [엔진별 실제 구현](docs/modules/intelligence-engines.md), [현재 검증 결과](docs/CURRENT_STATE.md), [후속 목표](ROADMAP.md)

### 구조도 관리

[SVG 원본](docs/architecture/system.svg)에서 노드와 연결선을 수정합니다. 다음 명령은 원본에서 [Mermaid](docs/architecture/system.mmd)와 [2640 × 2260 PNG](docs/architecture/system.png)를 생성합니다. 생성에는 `rsvg-convert` 또는 Node.js와 `sharp`가 필요합니다. `--check`는 Python 표준 라이브러리로 Mermaid의 노드와 연결선, PNG 크기와 청크, 원본 지문을 대조합니다.

```sh
python scripts/render_architecture.py
python scripts/render_architecture.py --check
```

## 모듈과 인터페이스

| 모듈 | 인터페이스 |
| --- | --- |
| Core | `Source`, `Scan`, `Record`, `Evidence`, `Requirement`, `Question` |
| Collector adapters | 기존 MCP 응답 → 출처 레지스트리와 source별 `Scan`. 등록 수와 실제 시도 수를 별도 관리 |
| Collector Factory | 공개 HTML 링크 → 선언형 식별 규칙 → 독립 페이지 대조 → 후보 저장 및 활성화 |
| Opportunity Store | 수집 실행, 공고 및 원문 관측, 필드 근거, 버전 및 규칙 이력 |
| Career Memory | 클라이언트별 읽기와 쓰기 권한, 프로필 버전, 문서 출처, 지원 기록, 작업 상태와 인수인계 |
| Eligibility, Matching and Applications | 공통과 프로그램별 요건, AND, OR, NOT, 증거가 있는 추천과 문항별 작성 컨텍스트 |
| Scholarship Mode | 자격과 지원 기간, 지급과 서류 관측값을 같은 공고와 개인 저장소에서 비교 |
| Integrations | CLI, 공개 조회 전용 로컬 빌더 어댑터, loopback WSGI REST, MCP stdio 및 Streamable HTTP. 원격 개인 경로는 요청별 보호 리소스 정책을 명시적으로 연결할 때만 등록 |

## 저장 및 갱신

공통 DB와 개인 DB는 별도 파일과 스키마 버전을 사용합니다. 수집 실행과 공고 관측은 한 트랜잭션으로 반영합니다. 공개 URL 식별자로 공고를 연결하되 제목만으로 병합하지 않습니다. 관측 이력은 출처와 식별자별로 쌓입니다. 시간이 오래된 응답과 접근 실패는 확인된 기록을 덮어쓰지 않습니다. 같은 우선순위의 근거가 다른 값을 주장하면 현재값과 대안을 함께 제공합니다.

개인 레코드를 여러 클라이언트가 동시에 수정하면 쓰기 트랜잭션 안에서 버전을 대조합니다. 공개 SQLite는 대량 검색과 수집 이력에 씁니다. 개인 SQLite의 일부 기록은 JSON, Markdown, JSONL로 내보냅니다. 사용자가 검토한 프로필과 작업 상태는 확인한 버전으로 반영합니다. [저장 원본과 파일 계약](docs/LOCAL-MEMORY.md)

신규 개발과 패키징은 MacBook Air M1에서 공통 트리를 사용합니다. 직접 HTTPS와 장시간 부하는 Ryzen Windows 데스크톱에서, 깨끗한 Windows 및 Ubuntu 설치는 MSI PS63과 게스트에서 검증합니다. [세 장비와 공통 평가 자료](docs/DEVICE-VERIFICATION.md)

모듈별 실행과 오류는 [인터페이스 문서](docs/modules/interfaces.md), 기술 선택의 이유는 [ADR 0001](docs/decisions/0001-modular-core.md), 개인정보와 동결 경계는 [보안 정책](SECURITY.md)에 있습니다.
