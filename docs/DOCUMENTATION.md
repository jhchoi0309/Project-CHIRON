# CHIRON 문서 작성 기준

## 현재 후보와 역사 기록

일반 설치와 업데이트는 [v0.4.2 공개 알파 안내](RELEASE-0.4.2.md)를 따릅니다. 실제 게시한 버전은 [GitHub 릴리스 목록](https://github.com/jhchoi0309/Project-CHIRON/releases)에서 확인하세요. v0.3.3의 동작과 한계는 [개발 아키텍처](../ARCHITECTURE.md)와 [엔진별 비교](../verification/033/README.md)에서 확인합니다. v0.3.2의 동작은 [0.3.2 통합 검증](../verification/032-next/README.md), 직전 기준은 [0.3.2rc1 검증 기록](../verification/prebuilder-oss/README.md)에서 확인합니다. rc2부터 rc6까지의 수치, 당시 실패와 게시 상태는 버전별 문서에서 확인할 수 있습니다.

v0.3.2와 v0.3.3 통합 시점의 GitHub 브랜치와 PR은 [체크포인트 이력](../CHECKPOINT.md)에서 확인합니다. 당시 실험에 사용한 커밋을 재현하려면 [복원 번들과 체크섬](../checkpoints/v0.3.3/README.md)을 사용합니다.

알파의 장비 시험은 [버전별 실행 절차](DEVICE-VERIFICATION.md)를 따릅니다. v0.3.1로 고정한 [독립 평가 절차](../benchmarks/scholarship/PUBLIC-ALPHA-INDEPENDENT.md)는 당시 제품을 대상으로 합니다. [rc6 독립 평가 절차](../benchmarks/scholarship/RC6-INDEPENDENT.md)는 동결된 rc6에서 당시 결과를 재현할 때 사용합니다.

### 문서를 고친 뒤 확인하기

저장소 루트에서 다음 명령을 실행합니다. 결과 JSON에서 `ok`와 `errors`를 확인하세요.

```sh
python scripts/verify_docs.py --inventory
```

검사기는 Git이 추적하는 파일과 새로 추가할 수 있는 파일에서 Markdown 목록을 만듭니다. 각 항목에 경로와 역사 기록 여부를 남깁니다. 내부 링크와 문단 제목, 예제에 나온 스크립트 경로, 설치 명령과 옵션, 코드 블록 문법을 검사합니다. 외부 링크는 개수만 기록하고, PowerShell이 없으면 해당 구문 검사를 미실행으로 표시합니다. 실제 장비에서 실행한 결과는 장비 보고서에 기록합니다.

| 확인할 내용 | 기준 자료와 검사 범위 |
|---|---|
| 소스와 공개 설치 버전 | [Python 패키지 선언](../pyproject.toml)과 런타임, SBOM, 플러그인 매니페스트의 버전을 대조합니다. 공개 설치 버전은 GitHub 게시 기록에서 따로 읽습니다. |
| 회귀 시험과 공고 수 | [검증 자료 목록](verification-sources.json)에서 장비와 클라이언트, 배포 키트의 커밋을 대조합니다. 회귀 시험과 공고 수는 검증한 커밋에 귀속됩니다. |
| MCP와 모듈 | 공개 도구 이름을 코드의 등록 선언 및 stdio, HTTP 실측 목록과 대조합니다. [v0.3.1 M01~M17 감사](modules/public-alpha-engine-audit.md)는 구현 범위와 [시험 결과](../verification/v031/module-review.json)를 연결합니다. [rc4 당시 판정](modules/rc4-implementation-audit.md)도 보존합니다. 동작과 판정의 타당성은 코드 리뷰와 실험으로 확인합니다. |
| 스키마와 구조도 | 저장소 내 JSON Schema의 문서와 참조 위치를 확인합니다. [구조도 원본](architecture/system.svg)과 Mermaid 및 PNG 산출물이 대응하는지도 검사합니다. |

검증 기준이 바뀌면 새 실행 기록을 별도 경로에 남기고 [검증 자료 목록](verification-sources.json)을 갱신합니다. 다음 명령은 [현재 상태](CURRENT_STATE.md)의 표시된 표를 재생성합니다. 변경 내용을 검토한 뒤 일반 검사도 다시 실행합니다.

```sh
python scripts/verify_docs.py --write-status
python scripts/verify_docs.py
```

과거 릴리스, 실험 원본, ADR과 팀 제안서는 당시 기록으로 보존합니다. 검토자는 문서 목록에서 바뀐 기능과 연결된 문서를 찾아 판단의 근거, 접근 권한, 시험 환경과 미검증 항목을 확인합니다.

이 기준은 README, 사용 안내, 모듈 설명, 변경 이력과 시험 보고서를 포함한 저장소의 한국어 문서에 적용합니다. 관련 문서를 고칠 때마다 적용합니다.

1. 코드를 읽고 측정 기록을 확인한 다음 사실을 고칩니다. 시도한 일, 통과한 범위, 남은 시험을 문장에 드러냅니다. 수치를 넣을 때에는 분자와 분모, 자료, 실행 환경과 기준 커밋을 함께 확인합니다.
2. `im-poet`의 기술 문서 기준으로 독자가 따라갈 순서를 잡습니다. 개발에 쓸 글은 동작과 조건이 눈에 띄게 구성하고, 보고서는 관측값에서 판단으로 이어지게 씁니다. 서문이 필요할 때에도 없는 장면이나 성과를 만들지 않습니다.
3. `k-humanizer` 기준으로 번역투와 겹치는 설명을 다듬습니다. 동작을 한 주체와 동사를 명시하고, 같은 대상을 같은 용어로 부릅니다. 문서의 말투와 사실의 확신 정도를 유지합니다.
4. `humanize-korean` 기준으로 변경 전후를 읽습니다. 문단 사이의 인과, 조건과 유보, 수치, 날짜, 권한과 고유명사가 그대로 전달되는지 확인합니다. 문체만 고치는 단계에서는 원본과 대조해 뜻이 달라진 구절을 되돌립니다. 제목과 본문에 가운뎃점, 긴 대시와 중간 길이 대시를 쓰지 않습니다. 코드, 경로, 직접 인용과 같은 원문 자료는 정확히 기록합니다.

스킬을 설치한 환경에서는 세 스킬의 현재 지침을 읽습니다. 별도 설치가 없는 팀원과 에이전트는 이 문서의 같은 기준으로 작성하고 검수할 수 있습니다. 스킬 파일 자체는 CHIRON 실행 의존성에 포함되지 않습니다.

| 판단에 사용할 기준 | 문서 |
| --- | --- |
| 지금 확인한 기능과 남은 실기 | [현재 상태](CURRENT_STATE.md), [v0.4.2 공개 범위와 설치 파일](RELEASE-0.4.2.md), [v0.4.0 공개 범위와 설치 파일](RELEASE-0.4.0.md), [v0.3.3 설치 파일과 범위](RELEASE-0.3.3.md), [rc2 게시 기록](RELEASE-0.3.0rc2.md), [rc6 개발 후보](RELEASE-0.3.0rc6.md), [rc5 검증](RELEASE-0.3.0rc5.md), [rc4 품질 검증](../verification/rc4-quality/README.md), [v0.3.0rc1 실측](../verification/v030rc1/README.md) |
| 사용자 설치와 진단 | [설치](INSTALLATION.md), [장비 검증](DEVICE-VERIFICATION.md), [클라이언트 검증](CLIENT-VERIFICATION.md) |
| 구조와 작업 범위 | [아키텍처](../ARCHITECTURE.md), [개발 로드맵](../ROADMAP.md), [보안](../SECURITY.md) |
| 지난 버전에서 관측한 결과 | [변경 이력](../CHANGELOG.md), [성능평가](../BENCHMARK.md), [이전 CI 기록](../verification/README.md) |

릴리스 파일과 원본 JSON에는 당시 커밋과 측정값을 보존합니다. 이후 결과는 새 기록으로 추가하고, 현재 설명에서 필요한 위치에 연결합니다. 영문 설치 문서의 명령, 버전, 범위는 [한국어 설치 안내](INSTALLATION.md)와 대조합니다.
