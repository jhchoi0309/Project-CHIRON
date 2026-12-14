# 공모전 공개 도구 7개 후보

[공개 서버](seven.py)는 기존 build.5의 도구 목록과 응답 형식을 유지하면서 [공식 공고 15건과 합성 예시 5건](catalog_seven.py)을 읽습니다. 공식 공고는 2026년 12월에 저장한 자료입니다. 현재 접수 여부는 각 기관의 원문에서 확인하세요.

당근 인턴은 마감 연도를 다른 출처에서 확인했고 성균관대 장학 공고는 접수 시작일과 요일이 서로 달랐습니다. 두 날짜 모두 근거 상태가 `PARTIAL`입니다. 마감일 필터 `closing_by`는 마감 근거가 `VERIFIED`인 공고만 고릅니다. 성균관대 공고는 시작일의 요일에 문제가 있어도 확인된 마감일로 검색할 수 있습니다.

## 검증과 재현

저장소 루트에서 개발용 의존성을 설치한 환경으로 실행하면 [검사 코드](verify_seven.py)가 도구 목록과 기존 결과 28개의 고정 해시를 대조합니다. 임시 공개 DB가 조회 전후에 같은지 확인하고 [공용 요청 처리기](../contest_scan/managed_compat.py)가 응답을 변환한 뒤의 바이트 수를 검사합니다.

```sh
PYTHONPATH=src python -m unittest -v tests.test_contest_seven
```

공모전 이미지가 필요하면 [후보별 이미지 재현 절차](../contest_scan/README.md)에 따라 [원본 커밋 ae0acd1](https://github.com/jhchoi0309/Project-CHIRON/commit/ae0acd18f44aa32a22c25e6846ded84e56808216)의 루트에서 빌드하세요. 현재 `main`의 루트 `Dockerfile`은 이 후보의 빌드에 사용하지 않습니다.
