# 업데이트, 복구와 제거

## 로컬 지원 자료의 백업

`0.4.0rc1`과 `0.4.0`의 개인 DB에는 가져온 증빙 원본과 검토 이력이 들어 있다. 사용자가 저장한 DOCX, PDF와 양식 검토용 HTML은 DB 외부에 있으므로 보관할 파일을 함께 백업한다. 실제 소유자의 자료를 검증용 새 설치 폴더로 옮길 필요는 없다. [저장 위치와 복구](APPLICATION-COPILOT.md)

macOS의 합성 계정에서 v0.3.3 → v0.4.0 업데이트 후 기존 개인 기록, 읽기 전용 키와 철회한 키의 접근 결과를 확인했습니다. 포트폴리오와 출력 파일이 있는 RC1 계정도 별도로 업데이트했습니다. [v0.3.3 이관 결과](../verification/copilot-040/public-release/upgrade-from-v033.json), [RC1 자료 보존](../verification/copilot-040/public-release/upgrade-from-rc1.json)

v0.3.3 개발 커밋 `0310085`의 Mac 설치 시험에서는 v0.3.1의 공개 공고, 합성 개인 기록과 승인한 초안을 보존했습니다. [업데이트 검증 기록](../verification/033/recovery/checkpoint-0310085/package.json)

이전 공개 rc2에서 v0.3.1로 업데이트할 때 Codex 한 곳만 연결한 설정, 합성 개인 기록과 읽기 및 쓰기 권한을 Mac에서 확인했습니다. [실제로 내려받은 공개 파일의 업데이트 결과](../verification/v031/published-update.json)

## 링크 하나로 최신 검증 버전 확인하기

저장소 링크와 함께 “CHIRON을 최신 검증 버전으로 업데이트해 줘. 기존 개인 데이터를 보존하고 정상 작동 여부까지 확인해 줘.”라고 요청하세요. 현재 설치의 버전, 설치할 때의 prefix와 데이터 경로부터 확인합니다. 설치된 릴리스가 이미 최신이면 상태와 연결을 검사합니다. 현재 설치가 게시된 후보보다 앞선다면 유지하고 비교한 버전을 알려드립니다.

[v0.4.2 공개 알파](https://github.com/jhchoi0309/Project-CHIRON/releases/tag/v0.4.2)의 설치 파일은 신뢰한 소스 폴더에서 `python scripts/fetch_release.py --tag v0.4.2 --output-dir ./chiron-download`로 받습니다. 출력에서 `status`가 `verified`인지 확인하고 `prerelease`, 태그 커밋, ZIP 경로와 SHA-256을 기록하세요.

같은 설치 prefix, 데이터 폴더와 클라이언트 범위를 사용합니다. 소스를 생략하면 기존 설치에 기록된 소스를 사용합니다. 아래 명령의 `ZIP_SHA256`을 검증 결과의 `zip_sha256` 값으로 바꾸고 설치 경로와 옵션을 확인하세요. 미리보기가 맞으면 `--dry-run`을 `--yes`로 바꿔 적용합니다.

```sh
python scripts/install.py update --source ./chiron-download/project-chiron-v0.4.2.zip --sha256 ZIP_SHA256 --dry-run
```

설치에 사용한 `scripts/install.py`와 같은 `--prefix`를 사용하세요. Windows에서는 아래 `python`을 `py -3`으로 바꿀 수 있습니다. 새 릴리스는 팀에서 승인한 배포 경로나 기존 권한이 있는 Git 저장소에서 받습니다.

v0.2.2rc2 장비 검증에서는 당시 키트의 격리된 설치 경로를 사용하세요. 기존 설치를 업데이트했다면 `doctor`를 실행하고 등록한 클라이언트에서 샘플 공고를 다시 검색합니다. [배포 ZIP과 검증 키트](INSTALLATION.md), [실측 범위](TESTING-MATRIX.md)

| 작업 | 명령 | 확인할 결과 |
| --- | --- | --- |
| 상태 | `python scripts/install.py status` | 현재 버전, 설치 프로필, 데이터 위치와 등록 대상 |
| 변경 미리 보기 | `python scripts/install.py update --source NEW_RELEASE.zip --dry-run` | 대상 버전과 변경 범위. 독립적으로 받은 ZIP 해시가 있으면 `--sha256 HASH` 추가 |
| 업데이트 | `python scripts/install.py update --source NEW_RELEASE.zip --yes` | 별도 환경에서 검증 후 활성 버전 전환. 이어서 `doctor` 및 실제 클라이언트에서 검색 |
| 복구 | `python scripts/install.py repair --yes` | 저장된 설치본과 의존성으로 실행 경로 및 설정 재검사. 외부에서 수정한 동명 설정은 충돌 사유를 확인 |
| 이전 실행 환경 | `python scripts/install.py rollback --yes` | 보관된 이전 세대와 데이터 스키마가 호환될 때 그 실행 환경 재선택 |
| 제거 | `python scripts/install.py uninstall --dry-run`, 그다음 `python scripts/install.py uninstall --yes` | CHIRON이 등록한 항목과 소유 파일을 정리. 기존 사용자 파일과 커리어 DB 유지 |

새 버전에서 처음 읽는 기존 DB는 스키마와 백업을 확인하세요. 스키마가 달라진 후 실행 파일만 되돌려도 DB까지 과거 시점으로 복원되지는 않습니다. 자동 업데이트는 꺼져 있습니다. 수동으로 클라이언트 자체에서 설치한 플러그인은 해당 클라이언트에서 제거합니다. 서로 다른 등록 방법의 이력은 각 소유자가 관리합니다.

v0.3.0으로 업데이트할 때 이전 개인 DB는 설치 단계에서 사본으로만 스키마 변환을 시험합니다. 개인 모드를 계속 쓰려면 클라이언트를 종료하고 `local-migrate`로 검증 백업을 만든 다음 변환합니다. 앱 설정을 다시 만들 때도 같은 데이터 폴더를 사용합니다. [이관과 복원](LOCAL-MEMORY.md)

런타임과 별도 등록한 `chiron-install`과 `chiron-opportunities`는 같은 클라이언트 이름과 범위로 관리합니다. Codex 사용자 설치의 예시는 다음과 같습니다. 다른 앱에서는 실제 등록명으로 바꾸고, 프로젝트에 설치했다면 원래의 `--scope project --project-dir PATH`를 사용하세요.

```sh
python scripts/install_skill.py status --client codex --scope user
python scripts/install_skill.py install --client codex --scope user --yes
python scripts/install_skill.py uninstall --client codex --scope user --yes
```

첫 줄은 각 스킬의 `skills[]` 항목에서 위치, 등록 상태와 소스 일치 여부를 확인합니다. 둘째 줄은 검증한 새 소스로 스킬을 갱신하고 셋째 줄은 선택한 클라이언트의 스킬 등록을 해제합니다. 설치 권한을 여러 앱이 공유하는 경로에서는 남은 등록을 확인합니다. 앱의 플러그인 관리 화면에서 등록한 확장은 같은 화면에서 해제합니다.

## 기존 v0.2.0rc1 데이터 사용

이전 기본 위치는 실행 폴더 아래의 `data/`였습니다. 계속 사용하려면 `--data-dir`에 기존 폴더의 절대 경로를 명시하세요. 설치본은 다른 폴더에서 기존 개인 DB를 검색하지 않습니다. 경로를 실제로 옮기려면 해당 클라이언트와 워커를 먼저 종료하고 별도의 빈 폴더에 SQLite 백업을 만든 뒤 `PRAGMA integrity_check`, 공개 공고의 ID와 수, 합성 계정의 내보내기 결과를 확인합니다. 팀원의 실데이터 이전과 원본 정리는 소유자가 개별 승인합니다.

## 개인 데이터 삭제

일반 제거는 데이터 디렉터리를 보존합니다. 계정 소유자가 본인의 공개되지 않은 데이터를 먼저 `chiron-core export`로 확인하고 보관할 수 있습니다. 본인 토큰이 설정된 세션에서 `chiron-core delete-account --confirm`을 실행하면 해당 계정의 개인 데이터가 삭제됩니다. 이미 사용한 외부 백업이나 별도로 복사한 파일은 그 소유자가 관리합니다.
