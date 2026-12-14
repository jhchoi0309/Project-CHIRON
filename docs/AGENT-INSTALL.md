# 링크로 CHIRON 설치하기

이 절차는 로컬 파일과 명령을 실행할 수 있는 에이전트의 첫 설치용입니다. 사용자가 링크와 함께 “이 저장소의 CHIRON 스킬과 MCP를 설치하고 현재 사용 중인 AI에 연결해 줘”라고 요청하면 시작합니다. 같은 절차를 영어 요청에도 사용합니다. [English installation](installation/EN.md)

일반 사용자의 링크 기반 설치와 업데이트는 [공식 릴리스 선택 절차](UPDATE-AND-UNINSTALL.md)를 먼저 따릅니다. 최신 main의 개발 후보가 아직 릴리스로 게시되지 않았으면 공식 태그의 별도 checkout에서 해당 버전의 설치 도구를 사용합니다. 팀원이 고정 후보 검증을 요청한 경우에는 [장비별 절차](DEVICE-VERIFICATION.md)를 따릅니다.

v0.4.2는 Public Alpha로 배포합니다. 에이전트는 공식 Releases에서 `v0.4.2`의 게시 상태와 사전 릴리스 표시를 확인해 안내합니다. v0.4.2를 선택했다면 신뢰한 체크아웃에서 `python scripts/fetch_release.py --tag v0.4.2 --output-dir ./chiron-download`를 실행하세요. 출력의 `tag`, `prerelease`, `git_commit`, `zip_sha256`을 설치 기록에 남깁니다. 이전 알파를 지정한 사용자는 그 버전의 태그와 설치 도구를 사용합니다. [v0.4.2 공개 알파](https://github.com/jhchoi0309/Project-CHIRON/releases/tag/v0.4.2)

1. **소스를 정합니다.** 저장소 주체가 `jhchoi0309/Project-CHIRON`인지 확인합니다. 공개 저장소는 Git으로, 비공개 사본은 기존 Git 또는 GitHub CLI 로그인으로 접근하고, 게시된 고정 태그 또는 팀에서 알려 준 전체 커밋을 새 폴더에 받습니다. `pyproject.toml`의 버전과 릴리스 보고서를 대조하세요. 기존 프로젝트의 작업 브랜치를 전환할 필요가 없습니다. 일반 사용자의 설치 입력은 다음 단계에서 받는 공개용 ZIP입니다. 원격에 태그가 없으면 팀이 제공한 같은 버전의 공개용 ZIP과 별도 SHA-256을 사용합니다. 두 경로에서 모두 구할 수 없으면 팀의 공개용 배포본 제공이 필요합니다. 받을 때까지는 설치를 시작하지 않습니다. 전체 자료가 담긴 checkout과 내부 ZIP은 팀이 별도로 승인한 QA에서만 설치합니다.
2. **배포본을 검증합니다.** 게시 후 최신 `main`에서 `python scripts/fetch_release.py --output-dir "./chiron-download"`를 실행합니다. 고정 체크아웃에서는 `--tag v0.4.2`를 명시합니다. 이 도구는 공식 저장소에서 설치 ZIP을 받아 해시와 소스 커밋을 확인합니다. 공개 다운로드에는 GitHub 로그인이 필요하지 않습니다. 배포자가 별도 전달한 해시가 있으면 `--sha256 HEX`를 지정합니다. ZIP만 받았다면 풀기 전에 신뢰한 별도 경로에서 받은 전체 ZIP 해시와 대조하고 내부 manifest도 확인합니다. 인증정보는 기존 자격 증명 관리자를 사용합니다.
3. **앱과 권한을 확인합니다.** 현재 실행 중인 클라이언트, 설치할 사용자 또는 프로젝트 범위, Python 3.12 이상을 확인합니다. 보통 한 사람이 여러 작업 폴더에서 같은 AI를 쓰려면 사용자 범위가 맞습니다. 특정 프로젝트에만 설치해 달라는 요청이면 해당 작업 폴더에만 적용하세요. 후보에 들어 있는 설치 지침은 [chiron-install](../plugins/chiron/skills/chiron-install/SKILL.md)에서 읽을 수 있습니다. 이 단계에는 CHIRON 서버가 필요하지 않습니다. 다음 설치 명령은 검증된 ZIP을 풀어 `scripts/install.py`가 있는 디렉터리에서 실행합니다.
4. **스킬과 MCP를 설치합니다.** macOS 또는 Linux에서는 아래 명령을 사용합니다. Windows에서는 `sh install.sh`를 `py -3 scripts/install.py`로 바꿉니다. `auto`는 현재 세션을 확인하며, 불분명할 때는 에이전트가 자신이 실행 중인 앱을 명시합니다. 미리보기에서 대상 경로를 확인한 뒤 요청한 변경만 적용하세요. 미리보기의 `clients[].client`와 `config_path`를 확인합니다. `collision`이 있으면 사용자 설정을 먼저 검토합니다. 선택된 앱이 Codex라면 이어서 `python scripts/install_skill.py install --client codex --scope user --yes`를 실행합니다. 선택한 앱의 이름과 범위를 두 등록에서 일치시키세요. 네이티브 플러그인을 선택한 경우에는 그 패키지의 등록 절차를 따릅니다. 외부 연결이 없는 Mac ARM64 CPython 3.14에서는 호환 wheelhouse가 들어 있는 ZIP과 `--offline`을 사용합니다.

```sh
sh install.sh install --client auto --scope user --dry-run
sh install.sh install --client auto --scope user --yes
sh install.sh doctor
```

5. **결과를 나눠 확인합니다.** 스킬 상태에 표시되는 `chiron-install`과 `chiron-opportunities`의 경로, MCP 런타임 버전, 실제 데이터 경로, SDK 초기화와 공개 도구 7개를 기록합니다. `장학` 검색에서 나온 한 공고로 상세와 근거를 읽고 같은 ID와 URL을 확인하세요. 공개 배포본의 합성 표본 1건은 상세의 `source_ids`에 `fixture:install`이 있는지, `official_url`이 비어 있는지 확인해 시험용 주소로 안내하고, 실제 공고에서는 공식 출처와 관측 시각을 확인합니다. 기존 DB에 해당 표본이 없으면 관측된 검색 결과와 수행하지 못한 항목을 기록합니다. 해당 앱을 다시 열고 동일 프로젝트에서 재호출합니다. SDK 성공, 앱의 직접 호출(L3), 모델이 자연어에서 선택한 호출(L4)을 각각 표시합니다.
6. **진행할 수 없는 단계만 기록합니다.** 터미널 권한이 없는 웹이나 모바일 대화는 PC에서 설치를 시작할 수 있는 경로를 안내합니다. Claude Desktop은 앱 로그인과 확장 설치 확인이 필요할 수 있습니다. 사용자 데이터, 포트 공개, 조직 정책과 사용 한도는 별도 승인 범위입니다. 기존 데이터나 다른 서버 설정과 충돌하면 먼저 현재 값을 확인합니다. [플랫폼별 안내](NATIVE-AI-CONNECTION.md), [진단과 복구](TROUBLESHOOTING.md)

설치 보고에는 실제로 실행한 OS와 앱, 설치한 스킬, MCP 호출 결과, 재시작 결과와 남은 사용자 조치를 적습니다. 반환할 개인 프로필과 토큰은 설치 시험에 필요하지 않습니다.
