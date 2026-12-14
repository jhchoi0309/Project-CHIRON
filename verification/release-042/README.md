# v0.4.2 공개 알파 검증

2026년 12월 14일 21시 46분 45초(KST)에 [GitHub 사전 릴리스](https://github.com/jhchoi0309/Project-CHIRON/releases/tag/v0.4.2)를 게시했다. 설치 ZIP은 `project-chiron-v0.4.2.zip`이다.

| 항목 | 확인한 값 |
| --- | --- |
| 태그와 ZIP의 제품 커밋 | `62062038a02935b286f818dc782a4ee5d37a6152` |
| [PR #53](https://github.com/jhchoi0309/Project-CHIRON/pull/53) 병합 | `d65e68ecf2ab023c7bc823a6b33f5539ffbfa4bf` |
| 로컬 시험, 제품과 병합 결과의 공통 Git 트리 | `cb1624d5c71e098fca98eb4a9f46b5a41c520bae` |
| 설치 ZIP의 SHA-256 | `aeb8fd4b124abd56d89487efeb09df397ef399565acf1b0fd45d1c7ec1d1ca4e` |

## 통합과 시험

[기존 작업 브랜치 40개](branches.json)와 제품 브랜치의 마지막 커밋을 병합 커밋과 비교했다. [41개 모두](ancestry.json) 병합 결과에 빠진 커밋이 없었다. 공모전용 원본과 일회성 전송 자료는 [당시 커밋](../../docs/BRANCH-INVENTORY.md)에서 확인할 수 있다.

macOS arm64, Python 3.14.7에서 [로컬 검증](local-gate.json)을 실행했다. 940건 중 937건이 통과했고 Linux 확장 속성 1건과 Windows 접근 제어 2건은 건너뛰었다. 문서 288개와 내부 링크 2,886개를 확인했다. 로컬 시험 커밋은 `077b036`이다. GitHub 제품 커밋은 브랜치 이력을 포함하며 두 커밋의 트리가 같다. GitHub에서 [세 운영체제의 합성 지원 과업](https://github.com/jhchoi0309/Project-CHIRON/actions/runs/49288768351)과 [빌더 후보 검사](https://github.com/jhchoi0309/Project-CHIRON/actions/runs/49288768365)가 통과했다.

## 설치와 복구

제품 커밋을 두 번 빌드했다. [빌드 결과](build.json)의 파일 15개가 각각 일치했고 설치 ZIP의 매니페스트와 파일 211개를 검증했다. GitHub에는 파일을 한 폴더로 모아 체크섬 목록을 다시 만들고 ZIP 전용 체크섬을 추가했다. 게시 후 [첨부 파일 16개](github-publication.json)의 GitHub 제공 SHA-256과 로컬 파일의 SHA-256이 모두 일치했다.

[새 설치, 업데이트와 복원](lifecycle.json)은 게시 전 동일한 ZIP으로 합성 계정에서 시험했다. v0.4.0의 개인 DB를 스키마 7에서 9로 옮기고 기존 테이블 17개, 파일 권한과 읽기 및 쓰기 범위를 대조했다. 백업으로 원본 행과 등록 설정을 복원했다. 실제 지원자 자료나 외부 제출, Windows 및 Linux 실기 설치는 이번 시험에 포함하지 않았다.

```sh
gh release download v0.4.2 --repo jhchoi0309/Project-CHIRON --dir ./chiron-042-download
(cd ./chiron-042-download && shasum -a 256 -c SHA256SUMS)
python scripts/verify_release.py ./chiron-042-download/project-chiron-v0.4.2.zip --sha256 aeb8fd4b124abd56d89487efeb09df397ef399565acf1b0fd45d1c7ec1d1ca4e
```
