# v0.4.2 Public Alpha

CHIRON은 내 컴퓨터에서 공식 공고와 자격 기록을 대조하고 지원 서류를 준비합니다. 새로 설치하면 합성 장학 공고 한 건으로 연결을 시험할 수 있습니다. 실제 공고를 찾을 때는 공식 게시판을 갱신한 뒤 원문과 확인 시각을 살펴보세요.

## v0.4.0에서 달라진 점

- 소유자가 허용한 로컬 AI에서 직무교육과 이전 장학금 수혜 이력을 기록하고, 학과 추천 등 준비할 조건이 남은 공고를 따로 조회할 수 있습니다. 개인 자격 기록 권한은 앱마다 설정합니다.
- 자격을 판정할 때 기록의 관측 시각과 효력 시작일을 함께 확인합니다. 오후 6시에 저장한 휴학 기록은 같은 날 오후 4시의 판정에 쓰지 않습니다. 철회한 기록은 과거 날짜를 조회해도 다시 사용하지 않습니다.
- Windows에서 축약한 폴더 이름을 실제 경로와 대조하고 한글이 든 클라이언트 설정을 읽는 과정을 고쳤습니다. 인수인계 파일의 제목을 읽을 때 본문의 줄바꿈을 보존합니다.

[자격 기록 사용법](https://github.com/jhchoi0309/Project-CHIRON/blob/v0.4.2/docs/QUALIFICATION-READINESS.md), [로컬 데이터와 권한](https://github.com/jhchoi0309/Project-CHIRON/blob/v0.4.2/docs/LOCAL-MEMORY.md)

## 설치와 업데이트

[GitHub 릴리스](https://github.com/jhchoi0309/Project-CHIRON/releases/tag/v0.4.2)의 설치 파일은 `project-chiron-v0.4.2.zip`입니다. Python 3.12 이상을 준비하고 신뢰한 CHIRON 소스 폴더에서 다음 명령을 실행하세요. Windows에서는 `python`을 `py -3`으로 바꿀 수 있습니다.

```sh
python scripts/fetch_release.py --tag v0.4.2 --output-dir ./chiron-download
```

검증 도구가 ZIP의 SHA-256과 내부 파일을 확인하고 `RELEASE-MANIFEST.json`의 `git_commit`을 태그가 가리키는 커밋과 대조합니다. 출력에서 `status`가 `verified`이고 `distribution`이 `public-synthetic`인지 확인하세요. 오프라인에서 별도로 받은 ZIP은 신뢰한 경로에서 받은 `project-chiron-v0.4.2.zip.sha256`의 값과 먼저 대조합니다.

처음 설치할 때는 검증한 ZIP을 새 폴더에 풀고 그 안의 `project-chiron` 폴더에서 아래 명령을 실행합니다. 미리보기에서 앱과 경로를 확인하고 두 번째 명령을 실행하세요. macOS arm64에서 CPython 3.14를 사용하면 설치 명령에 `--offline`을 추가해 ZIP에 담긴 MCP 의존성을 사용할 수 있습니다.

```sh
python scripts/install.py install --client auto --scope user --dry-run
python scripts/install.py install --client auto --scope user --yes
python scripts/install.py doctor
```

기존 설치를 갱신하려면 연결한 앱을 닫고 데이터 폴더, 키와 별도로 저장한 서류를 백업하세요. 기존 설치 경로와 클라이언트 범위를 유지하고 `update --source`에 검증한 ZIP의 경로를 지정합니다. 개인 DB 이전이 필요하면 백업을 확인한 뒤 진행하세요. 설치 후 앱을 다시 열어 ‘장학’을 검색하고 결과에서 같은 공고의 상세와 근거를 확인합니다.

[앱별 설치와 스킬 등록](https://github.com/jhchoi0309/Project-CHIRON/blob/v0.4.2/docs/INSTALLATION.md), [업데이트와 복원](https://github.com/jhchoi0309/Project-CHIRON/blob/v0.4.2/docs/UPDATE-AND-UNINSTALL.md)

## PDF와 DOCX 서류 작성

한글 글꼴을 준비하고 압축을 푼 `project-chiron` 폴더에서 서류 작성용 가상환경을 만듭니다. 아래 명령은 패키지 저장소에서 추가 의존성을 받습니다. 해당 가상환경은 소유자가 승인한 개인 클라이언트에 연결하세요.

macOS와 Linux에서는 다음 명령을 사용합니다.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install './dist/project_chiron-0.4.2-py3-none-any.whl[mcp,application-documents]'
.venv/bin/python -m chiron --version
```

Windows PowerShell에서는 다음 명령을 사용합니다.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install '.\dist\project_chiron-0.4.2-py3-none-any.whl[mcp,application-documents]'
.\.venv\Scripts\python.exe -m chiron --version
```

## 확인이 필요한 범위

이력이 없는 프로필과 공고별 진행 정보만으로 과거 상태를 모두 복원할 수는 없습니다. 원문이나 첨부가 부족하면 해당 조건을 직접 확인하세요. 연구용 본문 검토에서 모델이 제안한 조건으로 지원자를 자동 탈락시키지 않습니다. 실험용 거절 정책의 기본값은 `off`입니다.

실제 지원자의 시간 절감과 독립 평가에서의 적격 재현율은 확인되지 않았습니다. 서류와 근거를 검토하고 실제 채용 사이트 입력과 최종 제출은 직접 진행하세요. [연구 자료와 한계](https://github.com/jhchoi0309/Project-CHIRON/tree/v0.4.2/verification/semantic-042), [지원 서류 검토](https://github.com/jhchoi0309/Project-CHIRON/blob/v0.4.2/docs/APPLICATION-COPILOT.md)
