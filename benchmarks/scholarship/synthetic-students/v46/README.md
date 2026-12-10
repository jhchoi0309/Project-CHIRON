# v4.6 (2026-12-07, tuning sets only)

Profile-answerable items are no longer asked per notice (prompt v5 and stage-3 rules unchanged from v4.5):
- `catalog._profile_fact`: "외국인 교환학생" -> not KR citizenship (+ exchange status asked), "외국인 유학생" -> not KR,
  "수료생/수료자" -> enrollment == completed, "F/N 과목 없음/있음" -> f_grade.
- `judge`: citizenship is an optional fact (sensitive field in main); undeclared citizenship stays unknown and is asked.
- `predict`: a verified school year without a reference term decides only when the student's current year and the next
  year give the same answer (ineligibility still never rests on a termless year); an empty institution is plain
  INELIGIBLE, not INSTITUTION_NEAR_MATCH.

Tuning-set results (no final set scored yet): eval-v4 dev 288/306, val 274/279, tuning-v2 879/1000; false ELIGIBLE 0
and false INELIGIBLE 0 on all three. Only the empty-institution rule fired on dev/val (17 pairs NV -> INELIGIBLE);
the other rules need a new final set to be measured.

## Final set eval-v6 (scored once, 2026-12-07)
16 raw notices from 10 universities x 46 synthetic students = 736 pairs: 677/736 (92.0%), false ELIGIBLE 0,
false INELIGIBLE 1, eligible 3/9, conditional 16/17. The new v4.6 phrasings did not occur in this set; the one false
INELIGIBLE came from a catalog keyword match inside a programme name ("다문화탈북학생멘토링 장학"). Gold, students and
responses are not in this repository (hashes only).
