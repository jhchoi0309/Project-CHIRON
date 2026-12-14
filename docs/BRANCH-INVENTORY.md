# 개발 브랜치와 복구 이력 인벤토리

## 2026년 12월 14일 v0.4.2 통합

작업을 시작할 때 [원격 브랜치별 마지막 커밋](../verification/release-042/branches.json)을 기록했다. `main`의 `bf3f45b`에 작업 브랜치 40개 중 22개가 이미 포함돼 있었다. 나머지 18개는 아래 커밋과 선행 이력을 통합한다. 외부 포크의 초안 #21과 #52는 이 목록에 속하지 않는다.

| 원본 커밋 | 통합 범위 |
| --- | --- |
| `0019d0b` | 공모전 검증 기록, 기획서 대조와 영상 원고 |
| `96dc7a1` | v0.4.0 build.3부터 build.5까지의 오류 처리, 응답 대조와 합성 지원서 검증 |
| `114cbbf`, `db6f458` | 공고 15건, 스캐너, 공개 HTTP 프로필의 입력과 출력 검사, 날짜 근거 |
| `ae0acd1` | 기존 일곱 도구 계약, 응답 크기와 공식 자료의 근거 검사 |
| `79d680d`, `4759f44`, `21ef20a` | 전송용 번들, 복구와 0.4.1rc2 배포 검사 이력. 일회성 워크플로와 중복 번들은 각 커밋에서 보존한다. |

### 공모전 후보 재현

루트 Dockerfile은 v0.4.0 build.5를 사용한다. 로컬 v0.4.2에서는 [다섯 도구](../deploy/contest042/README.md), [스캐너](../deploy/contest_scan/README.md)와 일곱 도구를 각각 검사할 수 있다. 배포용 설치 ZIP은 공모전용 자료와 서버를 포함하지 않는다. 공모전의 빌드 제외 규칙과 고정 지문 검사는 판본별로 다르므로 해당 커밋의 Dockerfile과 워크플로를 함께 사용한다.

| 후보 | 고정 소스와 빌드 설정 |
| --- | --- |
| 전체 | [5840621](https://github.com/jhchoi0309/Project-CHIRON/tree/5840621308075b8cace9e92b5d7d44dd462ca8bc) |
| 스캐너 | [42aa758](https://github.com/jhchoi0309/Project-CHIRON/tree/42aa7582a8872e36b958ea8b5da74006abc715ab) |
| 호환판 | [114cbbf](https://github.com/jhchoi0309/Project-CHIRON/tree/114cbbf20b253539aa738d7e9b0de5015d56a3ce) |
| 일곱 도구 | [ae0acd1](https://github.com/jhchoi0309/Project-CHIRON/tree/ae0acd18f44aa32a22c25e6846ded84e56808216) |

이전 후보를 살펴보려면 새 경로에 해당 커밋을 펼친다. 아래 예시는 전체 후보를 선택한다.

```sh
git worktree add --detach ../chiron-contest3 5840621308075b8cace9e92b5d7d44dd462ca8bc
```

아래는 각 날짜에 확인한 브랜치 상태다.

## 12월 6일 모델 제안 검증

PR #36을 병합한 `main`의 `db984f9`에서 원격 브랜치 24개를 확인했다. `research/semantic-evidence-042`는 이번 검증과 PR에만 쓴다. 기존 복구 이력과 검증 이력, Builder 브랜치를 유지한다. [제품과 검증 내역](handoffs/2026-12-06-semantic.md)

## 12월 6일 자격 검토 작업

작업 시작 시 원격 브랜치 23개와 `main`의 `00b2822`를 확인했다. `fix/document-review-and-qualification-time`은 이 작업의 검증과 PR 전용이다. 통합 이후 작업은 최신 `main`에서 시작한다. 팀원 PR #21과 아래 보관 및 Builder 브랜치는 그대로 둔다. [작업 기록](handoffs/2026-12-06-eligibility.md)

`main`이 유일한 개발 기준이다. 연구와 인수인계는 각각 [PR #34](https://github.com/jhchoi0309/Project-CHIRON/pull/34)와 [PR #35](https://github.com/jhchoi0309/Project-CHIRON/pull/35)에서 검증했다. 작업은 최신 `origin/main`에서 시작한다.

## 원격 브랜치

2026년 12월 5일 20시 15분 KST에 통합 전 `main` `f9024f4`에서 원격 브랜치 22개를 확인했다. 당시 `main` 외 21개 중 18개 tip이 이미 `main`의 조상이었다. 20시 18분에 PR #34 병합 커밋 `18072ed`와 부모 `f9024f4`, `ab2197c`를 확인했다. 병합 직후 당시 21개 중 19개가 포함됐고 두 검증 전용 브랜치의 고유 이력만 남았다. 표의 고유 수는 통합 전 브랜치에만 있던 커밋 수이고, 뒤처짐은 당시 `main`에만 있던 커밋 수다. 정리 검토는 소유자가 별도로 승인할 때 검토할 목록이다. [조사 기준 커밋](https://github.com/jhchoi0309/Project-CHIRON/commit/f9024f41f2d3757095b15e35915ecac9878c7112)

| 브랜치 | 조사 당시 tip | 고유 | 뒤처짐 | PR #34 병합 후 포함 | 처리 |
| --- | --- | ---: | ---: | --- | --- |
| `bemyagent-v033-build6` | [e6a48b2](https://github.com/jhchoi0309/Project-CHIRON/commit/e6a48b227df16b93f5892abd42eb8cc33a271068) | 0 | 72 | 예 | 대회 참조 동결 |
| `bemyagent-v033-linux-check` | [0b8b5e7](https://github.com/jhchoi0309/Project-CHIRON/commit/0b8b5e71dec33d455c80518f79b5730a54c5eba0) | 0 | 74 | 예 | 대회 참조 동결 |
| `bemyagent-v033` | [0b8b5e7](https://github.com/jhchoi0309/Project-CHIRON/commit/0b8b5e71dec33d455c80518f79b5730a54c5eba0) | 0 | 74 | 예 | 대회 참조 동결 |
| `bemyagent-v040-candidate` | [1b3b231](https://github.com/jhchoi0309/Project-CHIRON/commit/1b3b231a60cdc230d47aac155d296153e819891f) | 0 | 31 | 예 | 대회 참조 동결 |
| `deploy/be-my-agent-v0.3.3` | [548d1d8](https://github.com/jhchoi0309/Project-CHIRON/commit/548d1d8714ce82f8a4a33366ee9398d7dd312b8c) | 0 | 80 | 예 | 대회 참조 동결 |
| `develop/application-copilot-040` | [30b1371](https://github.com/jhchoi0309/Project-CHIRON/commit/30b1371c52dca39a6773e8e7c7378961da0f3ae8) | 0 | 49 | 예 | 정리 검토 |
| `develop/be-my-agent-v040` | [c6d3681](https://github.com/jhchoi0309/Project-CHIRON/commit/c6d3681439c8ddf7b1762bd37b584729e991f133) | 0 | 32 | 예 | 대회 참조 동결 |
| `develop/persistent-eligibility-profile` | [a2a56db](https://github.com/jhchoi0309/Project-CHIRON/commit/a2a56dbdf054241dadaabe4a5c6e76b6b5af1402) | 0 | 26 | 예 | 정리 검토 |
| `develop/qualification-readiness-validation` | [0e896a5](https://github.com/jhchoi0309/Project-CHIRON/commit/0e896a53d349bd1dcbc68b49e93d2b1ff63fea1b) | 0 | 22 | 예 | 정리 검토 |
| `develop/040-workflow-intelligence` | [32b8057](https://github.com/jhchoi0309/Project-CHIRON/commit/32b8057415db9c0d3b3cf25b1d9f4aee2cd8340c) | 0 | 43 | 예 | 정리 검토 |
| `docs/branch-state-20261202` | [a4554b8](https://github.com/jhchoi0309/Project-CHIRON/commit/a4554b8c34a7a0c65fb652597346c057a6b2a74b) | 0 | 83 | 예 | 정리 검토 |
| `integrate/contest-history-dec04` | [61298fe](https://github.com/jhchoi0309/Project-CHIRON/commit/61298fe6b84706f984e97aba77e719b9db7be6f7) | 0 | 66 | 예 | 정리 검토 |
| `main` | [f9024f4](https://github.com/jhchoi0309/Project-CHIRON/commit/f9024f41f2d3757095b15e35915ecac9878c7112) | 0 | 0 | 예 | 정본 유지 |
| `recovery/transport-c53255f` | [4759f44](https://github.com/jhchoi0309/Project-CHIRON/commit/4759f447198ca73d580ddaf58bad8a2681d0cce2) | 8 | 21 | 고유 이력 남음 | 고유 이력 보관 |
| `recovery/v041rc1-verified-20261205` | [cb2eaf9](https://github.com/jhchoi0309/Project-CHIRON/commit/cb2eaf99782adb8b9c81683fc79c110afe4bfa22) | 0 | 5 | 예 | 검증 및 배포 참조 보관 |
| `release/public-alpha-033` | [e215066](https://github.com/jhchoi0309/Project-CHIRON/commit/e2150661f7e24d6f969bff772c66c4f1bf302d91) | 0 | 81 | 예 | 검증 및 배포 참조 보관 |
| `release/040-public-alpha-final` | [77006cb](https://github.com/jhchoi0309/Project-CHIRON/commit/77006cbc37b6302b40cf3111bc9eaef018da322e) | 0 | 39 | 예 | 검증 및 배포 참조 보관 |
| `release/040-publication` | [8a70488](https://github.com/jhchoi0309/Project-CHIRON/commit/8a7048860ac09ac3fe301361d5f5df304b6965c3) | 0 | 36 | 예 | 검증 및 배포 참조 보관 |
| `release/041-final-distribution` | [ed22e42](https://github.com/jhchoi0309/Project-CHIRON/commit/ed22e423760264569dc7e69233be02c3f72f594b) | 0 | 1 | 예 | 검증 및 배포 참조 보관 |
| `research/eligibility-generalization-20261205` | [ab2197c](https://github.com/jhchoi0309/Project-CHIRON/commit/ab2197ccaf51f7dea4bd27de775e87974cba8415) | 9 | 0 | 예 | PR #34 병합 후 정리 검토 |
| `verification/public-alpha-033` | [89c351d](https://github.com/jhchoi0309/Project-CHIRON/commit/89c351d767d9d41744c0c4c091698cf8133410c0) | 0 | 78 | 예 | 검증 및 배포 참조 보관 |
| `verification/041-final-distribution` | [21ef20a](https://github.com/jhchoi0309/Project-CHIRON/commit/21ef20acd542501b777ca6b12d531ffffb5cf105) | 1 | 2 | 고유 이력 남음 | 고유 이력 보관 |

### 병합 대상에서 제외한 두 검증 전용 이력

- `recovery/transport-c53255f`는 `87bf217`에서 갈라진 8개 커밋이다. 분기점 대비 파일 차이는 `.github/workflows/recover-c53255f.yml` 추가 1개다. 원본 rc1 번들을 한 차례 전송한 뒤 Windows 경로, SDK 초기화, 설치와 복귀를 재검증한 실험 이력이 있다. tip과 모든 부모 커밋을 기존 원격 브랜치에서 보관한다. [판본 `4759f44`](https://github.com/jhchoi0309/Project-CHIRON/commit/4759f447198ca73d580ddaf58bad8a2681d0cce2)
- `verification/041-final-distribution`은 `bc240a4`에서 갈라진 1개 커밋이다. 분기점 대비 파일 차이는 `.github/workflows/distribution-041rc2.yml` 추가 1개다. 고정한 rc2 설치 ZIP을 세 운영체제에서 검증한 원본 작업을 기존 원격 브랜치에서 보관한다. 두 워크플로는 `main`의 활성 CI 목록에서 제외한다. [판본 `21ef20a`](https://github.com/jhchoi0309/Project-CHIRON/commit/21ef20acd542501b777ca6b12d531ffffb5cf105)

### 팀원 포크와 공개 릴리스

PR #21의 `TooLazycat:feature/scholarship-real-gold-and-extraction-prompt`는 위 22개에 포함되지 않는 포크 브랜치다. tip은 `353b7c2`, 통합 전 `main`과의 공통조상은 `e32d92f`다. 당시 포크 고유 15개, `main` 고유 48개였다. 팀원의 명시적 동의 전까지 초안 PR을 보존한다. 비교에는 커밋 메타데이터만 사용했다. [PR #21](https://github.com/jhchoi0309/Project-CHIRON/pull/21)

태그는 `v0.1.0`, `v0.2.0rc1`, `v0.3.0rc2`, `v0.3.1`, `v0.3.3`, `v0.4.0`의 6개다. 공개 릴리스는 4개이며 모두 GitHub의 사전 릴리스 상태다. `v0.3.0rc2`, `v0.3.1`, `v0.3.3`은 자산이 각 10개, `v0.4.0`은 16개로 전체 46개다. 태그 객체 및 실제 커밋, 릴리스 자산 ID, 크기와 GitHub의 SHA-256 지문을 대조했다. [공개 릴리스](https://github.com/jhchoi0309/Project-CHIRON/releases)

## 인수인계 브랜치와 정리 목록

`docs/20261205-team-handoff`는 연구 통합 당시 `main` `18072ed640b133fd6e9046e005c45764bd0d8559`에서 분기한 문서 전용 임시 브랜치다. 병합 후에는 정리 검토 대상으로 보관한다. 이 브랜치와 원격 `main`의 정확한 SHA, 트리와 최종 차이는 [문서 통합 PR의 병합 기록](https://github.com/jhchoi0309/Project-CHIRON/pull/35)에서 확인한다. 원격 브랜치를 삭제하려면 별도 승인이 필요하다.

연구 통합 직후 전체 22개 중 `main`을 포함해 20개가 통합 이력에 포함됐다. 인수인계 브랜치까지 병합하면 원격 23개 중 `main`을 포함해 21개가 통합 이력에 속한다. 두 검증 브랜치에는 각각 고유 커밋 8개와 1개가 남는다. [통합 전 브랜치와 태그 및 배포 자산](../verification/consolidation-20261205/remote-inventory.json), [연구 통합 직후 전수 대조](../verification/consolidation-20261205/post-research-remote-inventory.json), [두 예외의 번들 복원 시험](../verification/consolidation-20261205/archive.md)

## 로컬 작업과 사용자 변경

20시 16분 KST 시점에 작업공간 체크아웃 36개, Git 저장소 17개를 조사했다. 로컬 브랜치 이름과 커밋 45쌍 중 39쌍은 연구 통합 이력에 포함된다. 별도 계보 6쌍 중 과거 복구 `94fcca7`은 main 이력의 `503ede7`과 파일 트리가 일치한다. 한 작업트리는 추적 수정 44개와 미추적 38개, 다른 작업트리는 미추적 14개를 보관한다. 세부 파일 내용을 공개하지 않고 소유자 검토 대상으로 남겼다. [로컬 브랜치별 계보, 작업트리, 미커밋 현황과 기존 보관 번들](../verification/consolidation-20261205/local-inventory.md)
