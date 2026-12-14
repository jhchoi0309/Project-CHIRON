# 온보딩

## Application Copilot을 처음 검증할 때

개발판을 빈 가상환경에 설치한 뒤 합성 포트폴리오 하나로 두 직무의 질문에 답한다. 원문을 바꿨을 때 그 경험을 사용하는 지원서가 재검토로 돌아가는지, 로컬 양식에서 정지한 상태가 실제 기업의 제출로 표시되지 않는지 확인한다. [등록과 명령](docs/APPLICATION-COPILOT.md), [측정 자료와 한계](verification/copilot-040/README.md)

## 팀원 첫 검증

v0.4.2의 새 설치에는 [공식 알파 설치 절차](docs/RELEASE-0.4.2.md)를 사용한다. 장비별 검증은 [버전별 실행 안내](docs/DEVICE-VERIFICATION.md)에서 대상 커밋을 먼저 확인한다. 제품 커밋, Python ABI, 자료의 SHA-256과 최초 실패 단계가 JSON에 남는다. 독립 장학금 정답은 담당자가 따로 보관하며 [평가 계약](benchmarks/scholarship/RC4-INDEPENDENT.md)에 따라 예측 이후 채점한다.

## 팀원 검증 순서

초기 수집을 시험하는 팀원은 공식 목록과 상세 도달 여부를 확인하고, 평가 담당자는 고정 원문과 해시를 먼저 대조합니다. 독립 정답은 평가 담당자만 보관합니다. [첫 공식 수집](docs/LIVE-COLLECTION.md), [모델 실험 재현](benchmarks/scholarship/HOST-STUDY.md)

v0.3.0에서는 여러 AI 클라이언트를 하나의 런타임에 연결합니다. [공용 메모리](docs/LOCAL-MEMORY.md)의 절차로 합성 계정의 권한과 인수인계를 시험합니다. 공고와 자격 평가를 맡는 팀원은 [장학금 정답지](benchmarks/scholarship/README.md)에서 개발용 자료와 독립 정답의 관리 절차를 확인하세요.

일반 개발은 GitHub의 최신 `main`에서 작업 브랜치를 만듭니다. v0.3.2 또는 v0.3.3의 원래 커밋으로 돌아가 시험하려면 `main`에 있는 [Git 번들 복원 절차](checkpoints/v0.3.3/README.md)를 따르세요.

릴리스를 재현할 때는 배포 manifest가 가리키는 제품 커밋을 체크아웃합니다. 이미 실행한 실기 결과와 비교하려면 장비 키트의 `0c9a6a1`을 사용하세요. Mac의 개발 가상환경은 `.venv`입니다. 아래 단계로 준비한 뒤 `.venv/bin/python -m unittest discover -s tests -t .`를 실행합니다. [장비별 재현](docs/DEVICE-VERIFICATION.md), [실제 클라이언트 시험](docs/CLIENT-VERIFICATION.md)

운영 담당자는 [로컬 HTTP 기동](docs/REMOTE-MCP.md), 계정 담당자는 [인증과 동의](docs/AUTHENTICATION.md), 수집 담당자는 [원문과 재생](docs/LIVE-COLLECTION.md)과 [대학 평가 재현](docs/collector-evaluation-022.md)부터 시작합니다. 빈 데이터 폴더에서 `chiron-core init-sample`을 실행하면 해당 배포본의 표본을 준비합니다. 과거 공고 218개 복원은 팀의 전체 검증 키트에서 재현합니다. `chiron-core ops-status`로 공개 DB와 워커 상태를 확인할 수 있습니다.

사용자는 [한국어 설치](docs/INSTALLATION.md) 또는 [English installation](docs/installation/EN.md)에서 시작하세요. 팀원은 설치/어댑터, 프로토콜/메모리, 수집/근거 중 담당 모듈을 선택하고 [모듈별 시험](docs/modules/distribution.md)과 [기존 수집 계약](docs/modules/collection-engine.md)을 실행합니다. 개인 계정 생성 시 `chiron-core account-new --token-file "/개인/폴더/chiron.token"`을 사용하면 새 파일에 토큰을 저장합니다. 승인한 클라이언트에만 이 파일 경로를 설정합니다.

1. `python --version`에서 3.12 이상인지 확인합니다. `python -c "import sqlite3; print(sqlite3.sqlite_version)"`로 SQLite 버전을 확인합니다.
2. `python run_chiron.py demo`와 `python -m unittest discover -s tests -t .`를 실행합니다. MCP 계약 시험은 SDK가 없으면 건너뜁니다.
3. MCP를 쓸 때는 `python -m venv .venv`로 환경을 분리하고 가상환경의 Python으로 `python -m pip install -c configs/distribution-constraints.txt -e ".[dev]"`를 실행합니다. M1의 rc2 재현은 CPython 3.14를 사용했습니다. 지난 후보의 Python 3.12, 3.14, 3.15용 Mac ARM64 잠금 파일도 `configs/wheelhouses/`에 있습니다.
4. 공개 공고를 다룰 때는 [기존 MCP 연결](docs/platforms/legacy.md)과 `sync-legacy --help`, 검증에 사용한 자료를 재생할 때는 `import-legacy --help`를 확인합니다. 동작을 이해하려면 [벤치마크](BENCHMARK.md)의 범위와 실패 코드부터 읽습니다.
5. 테스트 DB는 `--data-dir`로 작업 DB와 분리합니다. 별도 지정이 없으면 운영체제 계정의 CHIRON 데이터 폴더를 사용합니다. 기존 데이터는 `--data-dir`로 선택하세요. `.env.example`의 변수는 셸에서 명시적으로 설정합니다.

## 개인 기능 빠른 실행

```sh
export CHIRON_TOKEN_FILE="/absolute/private/directory/chiron.token"
python run_chiron.py account-new --token-file "$CHIRON_TOKEN_FILE"
python run_chiron.py put-profile /path/to/profile.json
python run_chiron.py put-experience /path/to/experience.json
python run_chiron.py recommend
python run_chiron.py prepare /path/to/question.json OPPORTUNITY_ID
python run_chiron.py application OPPORTUNITY_ID
```

예시 경로를 본인만 접근할 수 있는 기존 폴더로 바꾸세요. PowerShell에서는 첫 줄에 `$env:CHIRON_TOKEN_FILE = "C:\개인폴더\chiron.token"`을 사용합니다. 명령은 새 파일에만 토큰을 쓰고 콘솔에는 파일 기록 결과를 표시합니다.

```json
{"major":"전력","enrollment":"enrolled","interests":["전력"],"preferred_categories":["internship"]}
```

```json
{"title":"합성 전력 실습","action":"측정 데이터를 정리했습니다.","tags":["전력"],"status":"user_confirmed"}
```

```json
{"question":{"prompt":"전력 실습에서 수행한 역할을 설명해 주세요.","limit":500,"unit":"characters"}}
```

개인 계정은 `profile`, `export`, `delete-experience --confirm`, `delete-account --confirm`로 관리합니다. 초안 승인은 `approve-draft --confirm`에서, 실제로 지원했다는 사용자의 확인은 `mark OPPORTUNITY_ID submitted --confirm`에서 기록합니다.

## 새로운 대학 게시판 추가

1. 이용 조건과 공식 호스트를 확인하고 `configs/site.example.json`을 복사해 출처를 정의합니다. 전국 후보 데이터 CSV는 `universities --help`로 구조를 확인합니다.
2. `board-discover`에 홈페이지와 파일 또는 `--live`를 입력해 게시판 후보를 확인합니다.
3. `board-develop`에 후보 게시판, 별도 페이지, 독립적으로 확인한 전체 URL→제목 JSON을 넣습니다.
4. 검증이 통과한 규칙을 로컬 운영자가 `board-activate SOURCE VERSION --approve`로 적용합니다. `board-collect`로 재사용하고 액티브 버전의 구조가 바뀌면 `board-repair`를 실행합니다.
5. 오작동하면 이전 검증 버전을 다시 지정합니다. 테스트 자료의 `mode=fixture` 규칙은 실제 네트워크 수집에 사용할 수 없습니다.

## 첫 수집과 평가 재현

1. 일반 설치와 MCP 등록은 [설치 안내](docs/INSTALLATION.md)를 따릅니다. 개발 checkout에서 설치 전 코어 시연을 해 보려면 Python 3.12 이상으로 `python run_chiron.py demo`를 실행합니다. Windows에서는 `py -3.12`를 사용해도 됩니다.
2. `python run_chiron.py demo-collection`에서 `deadline.quote`, `failed_scan.code`, `repair.reused_records`, `rollback_restored`를 확인합니다. 시연용 데이터는 임시 폴더에서 실행됩니다.
3. `python run_chiron.py --data-dir rcdata inventory-import`와 `python run_chiron.py --data-dir rcdata university-import`를 실행합니다. 메뉴, 별도 페이지의 제목, 상세 본문을 확인하는 절차는 [수집 엔진 가이드](docs/modules/collection-engine.md)에 있습니다.
4. `python benchmarks/fieldwork/verify.py`, `python benchmarks/evaluation/run.py --panel fieldwork`, `python benchmarks/evaluation/faults.py`로 이전 고정 자료를 재현합니다. rc2의 상세와 페이지 이동은 `python -m unittest tests.test_notice_details tests.test_pagination_rc2 -v`로 확인합니다. 공식 게시판 직접 요청은 [장비별 평가](docs/DEVICE-VERIFICATION.md)를 따릅니다.
5. 로컬 공개 REST의 추가 경로는 `/v1/sources`, `/v1/sources/{source_id}`, `/v1/opportunities/{id}/evidence`와 `/v1/opportunities/{id}/history`입니다. 기존 MCP 목록에 이 조회를 더하려면 `chiron-mcp --collection`을 사용합니다. 운영자 변경은 로컬 CLI에서 실행합니다.

## 현재 후보의 빌드 검증

출력 폴더를 두 곳 준비하고 동일한 제품 커밋, Python과 wheelhouse로 `scripts/build_distribution.py`를 두 번 실행합니다. 배포 파일의 SHA-256과 ZIP 내부 목록을 대조한 뒤 빈 경로에 설치합니다. 태그와 설치 ZIP에서 제품 커밋을 각각 확인하세요. [v0.4.0 배포 안내](docs/RELEASE-0.4.0.md), [v0.3.1 당시 빌드 결과](docs/RELEASE-0.3.1.md)

## v0.2.2rc2 검증 키트 재현

릴리스 ZIP을 검사하면 Git 커밋, 확인한 파일 수와 ZIP 전체의 SHA-256이 출력됩니다. `EXPECTED_SHA256`은 배포자가 따로 전달한 값으로 바꿉니다. 장비 검증 ZIP의 해시 확인 방법은 [장비 안내](docs/DEVICE-VERIFICATION.md)에 있습니다.

```sh
python scripts/verify_release.py /path/to/project-chiron-v0.2.2rc2.zip
python scripts/verify_release.py /path/to/project-chiron-v0.2.2rc2.zip --sha256 EXPECTED_SHA256
```

Python 빌드 환경에 `pyproject.toml`이 고정한 `setuptools==84.2.1`을 준비합니다. 아래 명령의 출력 폴더는 아직 존재하지 않아야 하며, `/path/to/314`에는 검토한 Mac ARM64 CPython 3.14 wheelhouse를 지정합니다. 빌드 도구가 타임스탬프, 해시 시드와 UTC 환경을 고정하고 wheel 목록과 lock을 대조합니다.

```sh
python scripts/build_distribution.py --revision 0c9a6a15eb250beec8d815efc9e9e1ddac21fd3b \
  --output /path/to/new-build --wheelhouse macos-arm64-cp314=/path/to/314
python scripts/package_device_kit.py --release /path/to/new-build/project-chiron-v0.2.2rc2.zip \
  --sha256 RELEASE_SHA256 --output /path/to/CHIRON-v0.2.2rc2-device-kit.zip
```

`RELEASE_SHA256`은 첫 명령이 출력한 릴리스 ZIP의 해시입니다. 두 번 빌드할 때는 다른 출력 경로를 사용합니다. ZIP을 새 경로에 풀어 오프라인 설치와 통신을 검사합니다. [검증한 패키지의 해시](verification/rc2/kit-reproduction.json)
