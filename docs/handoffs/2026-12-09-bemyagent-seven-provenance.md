# 공개 도구 7개 후보의 날짜 근거 보강

공개 도구 7개 후보 `8c22e63`에서 분기했다. PR #49에서 확인한 두 날짜를 기존 응답의 `status`, `locator`, `url`로 표시한다. 도구 설명과 입력 스키마, 응답 키를 유지한다. 공식 공고 15건과 합성 예시 5건을 같은 저장소에서 읽는다. [출처를 대조한 PR #49](https://github.com/jhchoi0309/Project-CHIRON/pull/49)

| 공고 | 근거 표시 |
| --- | --- |
| 당근 인턴 `5843608003` | 신청 예정 마감은 2026년 12월 13일 23:59 KST다. 당근 원문을 `official_url`에 유지하고 `deadline_at`의 `url`에 연도를 확인한 한국외대 모집 안내를 표시한다. 날짜 근거는 `PARTIAL`이다. [당근 채용](https://careers.daangn.com/jobs/role/5843608003/) [한국외대 모집 안내](https://job.hufs.ac.kr/job/ncEm/job/rcrt/nor/rcrt/view.do?dataSeq=1112325) |
| 성균관대 장학 `142523` | 접수 시작은 원문의 숫자 표기인 2026년 12월 2일 09:00 KST를 보존한다. `starts_at`에 달력과 원문 요일이 어긋난다는 근거와 `PARTIAL`을 표시한다. 신청 마감 12월 14일 09:00 KST는 `VERIFIED`다. [성균관대 공지](https://www.skku.ac.kr/skku/campus/skk_comm/notice01.do?articleNo=142523&mode=view) |

기존 `closing_by` 필터는 `VERIFIED` 마감만 사용한다. 2026년 12월 9일을 기준으로 당근 공고는 일반 검색에서 1건, 12월 13일까지의 마감 조건에서는 0건이다. 성균관대 공고는 12월 14일까지의 마감 조건에서 1건이다. [고정 시각의 회귀 시험](../../tests/test_contest_seven.py)

응답의 `observed_at`은 원래 저장 묶음의 시각이다. 두 공고 모두 12월 5일 13:28:03 KST 묶음에 속한다. 성균관대 공지의 수정일 12월 7일과 출처 재확인일 12월 9일, 전체 관측 묶음 세 개의 범위는 PR #49의 기록을 따른다. [날짜 근거와 관측 범위](https://github.com/jhchoi0309/Project-CHIRON/blob/114cbbf20b253539aa738d7e9b0de5015d56a3ce/docs/handoffs/2026-12-09-bemyagent-catalog-provenance.md)

로컬에서 회귀 시험 39개를 통과했다. 표준 MCP SDK로 정상 호출 76건과 입력 거부 3건을 확인했다. 승인 build.5의 도구 목록과 기존 응답의 검증 항목 28개의 해시가 일치했고, 조회 전후의 저장소 해시도 같았다. 별도 ASGI 대조에서 기준 후보와 이 후보에 각각 84건을 호출했다. 두 날짜의 상태와 근거 표시만 달라졌다. [기존 계약과 날짜 근거 검사](../../deploy/contest_seven/verify_seven.py)
