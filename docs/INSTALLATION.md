# CHIRON 설치

## v0.4.2 Public Alpha

[GitHub 릴리스](https://github.com/jhchoi0309/Project-CHIRON/releases/tag/v0.4.2)에서 설치와 업데이트에 쓰는 `project-chiron-v0.4.2.zip`을 확인하세요. 설치 도구는 ZIP의 SHA-256을 대조하고 파일 안의 제품 커밋이 태그와 일치하는지 검사합니다. 소스 압축 파일과 팀의 내부 QA 키트는 개발과 검증에 사용합니다.

Python 3.12 이상과 사용자에게 쓰기 권한이 있는 로컬 디스크가 필요합니다. 기본 설치는 전용 가상환경에 MCP SDK와 PDF 파서를 설치하고 현재 앱에 `chiron-mcp`를 연결합니다. 공고는 로컬 stdio에서 공개 읽기 도구로 조회합니다. 소유자가 허용한 개인 클라이언트는 같은 데이터 폴더를 사용합니다. [공용 로컬 메모리](LOCAL-MEMORY.md), [선택형 HTTP 연결](REMOTE-MCP.md)

PDF와 DOCX 서류를 직접 만들려면 한글 글꼴과 `application-documents` 의존성이 필요합니다. [선택 기능 설치](RELEASE-0.4.2.md), [포트폴리오 등록](OWNER-APPLICATION-PILOT.md), [v0.4.0 선택 패키지 검증 기록](../verification/copilot-040/dependencies/README.md)

## 빠른 시작

파일과 터미널을 사용할 수 있는 AI에 저장소 링크와 요청 한 문장을 보내세요.

```text
https://github.com/jhchoi0309/Project-CHIRON
이 저장소의 CHIRON 스킬과 MCP를 설치하고 현재 사용 중인 AI에 연결해 줘.
```

신뢰하는 소스 폴더에서 아래 명령을 실행하세요. 출력의 `status`가 `verified`이고 `tag`가 `v0.4.2`인지 확인합니다. 설치 파일을 받을 수 없으면 기존 설치를 유지하세요.

```sh
python scripts/fetch_release.py --tag v0.4.2 --output-dir ./chiron-download
```

처음 설치할 때는 검증한 ZIP을 새 폴더에 풀고 그 안의 `project-chiron` 폴더에서 아래 명령을 실행합니다. 업데이트할 때는 기존 설치 경로와 데이터 폴더를 확인한 뒤 원본 ZIP을 `update --source`에 지정합니다. [업데이트와 데이터 보존](UPDATE-AND-UNINSTALL.md), [에이전트용 지침](AGENT-INSTALL.md), [English installation](installation/EN.md)

**설치 관리자 경로.** 현재 앱 하나에 공개 MCP와 설치 스킬을 연결합니다. 먼저 아래 미리보기로 대상 앱과 범위를 확인합니다. 일반적인 개인 설치는 사용자 범위를 선택합니다. 프로젝트에만 연결할 때는 `--scope project --project-dir "프로젝트 경로"`를 사용하세요.

| 환경 | 미리보기 | MCP 설치 |
| --- | --- | --- |
| macOS, Linux | `sh install.sh install --client auto --scope user --dry-run` | `sh install.sh install --client auto --scope user --yes` |
| Windows PowerShell | `py -3 scripts/install.py install --client auto --scope user --dry-run` | `py -3 scripts/install.py install --client auto --scope user --yes` |

세션에서 앱을 판별할 수 없으면 에이전트가 자신의 실행 환경을 확인해 `--client codex`, `--client claude`, `--client gemini` 또는 `--client antigravity`를 지정합니다. 설치 스킬 `chiron-install`과 공고 사용 스킬 `chiron-opportunities`는 한 명령으로 등록합니다. MCP와 같은 클라이언트 이름과 범위를 사용하세요. 예를 들어 Codex라면 `python scripts/install_skill.py install --client codex --scope user --yes`입니다. Windows에서 `python` 대신 `py -3`를 사용할 수 있습니다. 스킬은 별도로 `python scripts/install_skill.py status --client codex --scope user`에서 확인합니다.

**앱의 플러그인 경로.** 지원되는 앱은 배포 ZIP의 `dist/plugins/`에서 자신의 패키지를 선택할 수 있습니다. 먼저 관리 런타임을 설치하고 동일 앱의 MCP를 두 번 등록하지 않도록 한 방식을 선택합니다. Claude Desktop 확장에는 MCP 런처가 들어가며 앱 내 승인 절차가 있습니다. 다른 앱의 스킬 설치 실적은 따로 확인합니다. [앱별 연결](NATIVE-AI-CONNECTION.md), [패키지 목록](PLUGIN-DEVELOPMENT.md)

런타임 선택에는 `CHIRON_INSTALL_PYTHON`에 사용할 Python의 절대 경로를 지정할 수 있습니다. Python 3.12 이상이 없으면 사용자용 [Python 배포](https://www.python.org/downloads/)를 안내합니다. Node 런처가 필요한 플러그인에서는 호스트 제공 런타임을 확인한 뒤 필요한 경우 [Node.js 배포](https://nodejs.org/en/download)로 연결합니다. PowerShell 스크립트 사용이 제한된 장비는 위 Python 명령으로 실행할 수 있습니다.

설치 뒤 `python scripts/install.py doctor`로 공개 DB와 stdio 연결을 점검합니다. 앱을 다시 열고 한글 '장학'으로 검색한 공고의 ID와 URL을 상세와 근거에서 대조하세요. 공개 키트의 공고 상세에서는 `source_ids`의 `fixture:install`과 `official_url=null`을 확인합니다. `sample_mode`는 초기화 결과에서 확인합니다. example.org 주소는 시험에만 사용합니다. 실제 공고의 출처 URL과 관측 시각은 그 공식 기관의 원문과 함께 확인합니다. SDK의 호출, 앱이 수행한 직접 호출, 실제 모델이 선택한 도구를 따로 기록합니다. [사용 앱 검증](CLIENT-VERIFICATION.md)

## 저장 위치와 자료 보존

| 운영체제 | 사용자 자료 | 관리되는 실행 환경 |
| --- | --- | --- |
| macOS | `~/Library/Application Support/CHIRON` | `~/Library/Application Support/CHIRON-runtime` |
| Windows | `%LOCALAPPDATA%\CHIRON` | `%LOCALAPPDATA%\CHIRON-runtime` |
| Linux | `$XDG_DATA_HOME/chiron` | `$XDG_DATA_HOME/chiron-runtime` |

Linux에서 절대 경로인 `XDG_DATA_HOME`이 비어 있으면 `~/.local/share`를 사용합니다. `--prefix`로 실행 환경을, `--data-dir`로 공개, 개인 DB의 상위 디렉터리를 지정할 수 있습니다. 새 설치에서 데이터 경로의 우선순위는 `--data-dir`, `CHIRON_DATA_DIR`, OS 기본 경로입니다. 기존 설치는 저장된 경로를 재사용합니다. 두 디렉터리는 서로 독립된 경로여야 합니다. 다른 파일이 있는 미관리 실행 폴더는 설치 대상으로 사용하지 않습니다.

첫 실행의 표본은 배포본에 따라 다릅니다. 합성 자료나 과거 관측을 현재 신청할 수 있는 공고로 안내하지 않습니다. 설치 관리자는 기존 공개 DB의 식별자와 스키마를 확인하고 전환 시 `<prefix>/backups`에 복사본을 두고 검사합니다. 이전 개인 DB의 스키마 전환은 사본에서 먼저 검증합니다. 소유자가 개인 모드를 계속 쓰려면 `local-migrate`로 백업과 전환을 실행합니다. [개인 DB 이관](LOCAL-MEMORY.md)

## 설치 소스와 프로필

| 입력 | 검증 |
| --- | --- |
| `--source /path/to/project-chiron` | 소스, 패키지 데이터, 의존성 메타데이터와 실행 명령이 맞는 기존 wheel을 사용하거나 격리한 입력 복사본에서 빌드 |
| `--source /path/to/release.zip --sha256 HEX` | 전체 ZIP의 외부 해시, manifest의 파일 목록과 각 파일 해시, CHIRON wheel의 RECORD |
| `--source /path/to/unpacked --sha256 HEX` | `RELEASE-MANIFEST.json`의 외부 해시, 등록된 구성원과 wheel |
| `--source /path/to/project_chiron-VERSION-py3-none-any.whl --sha256 HEX` | 설치할 wheel 자체의 외부 해시, 패키지 이름, 버전, RECORD |

`--source` 생략 시 설치기가 들어 있는 배포 디렉터리나 checkout을 사용합니다. 해시는 배포자가 별도 전달한 신뢰 가능한 값을 사용할 수 있을 때 지정합니다. 입력에 함께 들어 있는 manifest의 자체 일관성 확인과 배포자 인증은 별개입니다.

| 프로필 | 설치되는 기능 |
| --- | --- |
| `--profile mcp` | 기본. 코어, 고정된 MCP SDK와 PDF 파서, 공개 stdio 연결 확인 |
| `--profile core` | 외부 런타임 패키지 없이 기본 CLI, SQLite, 샘플 공고 검색 |
| `--profile dev` | MCP 프로필과 Ruff 개발 도구 |

이미 wheel이 있는 core 설치는 오프라인에서 실행할 수 있습니다. `--venv /new/path`는 이전 버전에서 제공한 독립 core 설치 방식입니다. 새 가상환경 경로를 받으며, 실행 환경을 세대별로 유지하는 설치와는 별도로 운영합니다.

## 오프라인 설치

오프라인 의존성이 들어 있는 배포본에는 `--offline`을 사용합니다. 이 알파 ZIP에는 Apple Silicon macOS의 CPython 3.14용 `wheelhouses/macos-arm64-cp314`가 들어 있습니다. v0.2.2rc2 장비 검증 키트의 대상과 해시는 `START-HERE.md`에서 찾을 수 있습니다. [실장비 절차](DEVICE-VERIFICATION.md)

다른 플랫폼이나 별도 키트에는 대상 Python, OS, CPU용 wheelhouse와 별도로 확인한 lock 해시를 지정합니다.

```sh
python3.14 scripts/install.py install --offline \
  --source /path/to/release.zip --sha256 ZIP_SHA256 \
  --wheelhouse /path/to/target-wheelhouse --lock-sha256 LOCK_SHA256
```

식별자 `ZIP_SHA256`과 `LOCK_SHA256`은 64자리 실제 값으로 바꿉니다. `requirements.lock`은 모든 패키지의 정확한 버전과 wheel 해시를 포함해야 합니다. 설치기는 `pip --no-index --only-binary=:all: --require-hashes`로 검사합니다. 오프라인 설치 중 키트가 없거나 wheel과 해시가 일치하지 않으면 해당 원인을 반환합니다. checkout에서 직접 오프라인 빌드하는 경우에는 고정된 빌드 백엔드 wheel과 그 해시도 필요합니다. `scripts/prepare_wheelhouse.py --help`에서 대상 플랫폼용 키트 준비 명령을 확인할 수 있습니다.

## AI 클라이언트 등록

사용자가 여러 앱을 요청한 경우에만 `--client`를 반복해 지정합니다. 예를 들어 Codex와 Claude Code를 특정 프로젝트에서 함께 사용하려면 다음 명령으로 대상 경로부터 확인합니다.

```sh
sh install.sh install --client codex --client claude --scope project --project-dir "/path/to/my/project" --dry-run
```

`--client all`은 여러 앱 연결을 명시적으로 요청했을 때 선택할 수 있습니다. 임시 시험에는 `--client-home /absolute/test/home`, 별도 런타임과 데이터 경로를 사용합니다. 실제 여러 앱에서 개인 자료를 함께 쓰려면 각각 권한을 부여해야 합니다. [클라이언트별 권한](LOCAL-MEMORY.md)

등록 결과의 실행 파일은 설치 결과의 `python`입니다. 인수는 `-I -m chiron --data-dir <절대 경로> mcp --collection`입니다. 클라이언트를 다시 시작한 뒤 `chiron-mcp` 도구 목록에서 공개 공고를 조회합니다. 클라이언트가 표시하는 작업 폴더 신뢰, 서버 사용 확인 등은 해당 클라이언트에서 결정합니다. 개인 메모리 접근에는 별도 승인과 인증이 필요합니다.

## 유지보수

| 명령 | 결과 |
| --- | --- |
| `status` | 현재 버전, 프로필, 데이터 경로, 활성 세대, 진행 중 작업 |
| `doctor` | 실행 파일 무결성, 공개 DB, MCP 프로필의 실제 연결과 재연결 검사 |
| `update --source PATH` | 후보를 격리 검증하고 기존 실행 경로를 유지하며 전환 |
| `repair` | 등록된 wheel 해시로 실행 환경을 다시 만들고 검증 |
| `rollback` | 이전 검증된 실행 환경이 현재 DB를 읽을 수 있는지 확인한 뒤 전환 |
| `uninstall --yes` | 설치 기록과 일치하는 실행 파일 및 설치기가 등록한 MCP 설정 제거 |

다른 위치를 선택했다면 매번 같은 `--prefix`를 전달합니다. 동일 wheel과 프로필로 다시 설치하면 기존 세대를 재사용합니다. `CHIRON_FREEZE=1`에서 `status`와 `doctor`는 실행할 수 있습니다. 변경 작업은 동결을 해제한 뒤 실행합니다.

제거 시 사용자 데이터, 공개 DB 백업, 수정했거나 따로 추가한 파일을 보존합니다. 실행 런처 자체를 다시 만들어야 할 때 기존 디렉터리 전체는 결과의 `launcher_backup` 경로에 남습니다. 중단된 전환은 다음 변경 명령이 재개하거나 검증된 이전 실행 환경으로 되돌립니다. 스키마가 이미 진행돼 이전 실행 환경으로 안전하게 돌아갈 수 없으면 `recovery_pending`을 표시합니다. 이 경우 원인을 해결한 뒤 `repair`를 다시 실행합니다. SQLite의 최신 사용자 변경을 덮어쓰는 방식으로 복구하지 않습니다.

## 설치 후 실제 공고 받기

새로 설치하면 합성 장학 공고 한 건으로 연결을 시험합니다. 공식 게시판에서 공고를 받으려면 압축을 푼 폴더에서 macOS와 Linux는 `sh install.sh refresh-public`, Windows는 `py -3 scripts/install.py refresh-public`을 실행하세요. 최초 설치 때 별도 경로를 지정했다면 같은 `--prefix` 값을 사용합니다. [실시간 수집과 재시도](LIVE-COLLECTION.md)
