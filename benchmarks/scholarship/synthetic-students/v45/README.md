# v4.5 (2026-12-07)

Changes tuned on eval-v4 dev/val only, then frozen (FREEZE-v45.sha256):
- extraction prompt v5 (`prompt-v5.md`): no [본인확인] for items decidable from notice + student data; checklist for alternative tracks and exclusions.
- `stage3.R_VOTE = "no_inel"`: reconciled tree R still votes, but INELIGIBLE needs both extractions A and B.
- kept from v4.4: 'unrelated' release of restricting holds, attachment-criteria guard.

New final set eval-v5 (16 raw notices from 10 universities, directly fetched, x 46 synthetic students = 736 pairs), scored once:
704/736 (95.7%), false ELIGIBLE 0, false INELIGIBLE 1, false CONDITIONAL 1, eligible 7/14, conditional 19/26.

Gold, students, notice bodies and model responses are not in this repository (hashes only). The gold-side scripts
(`eval5_gold.py`, `eval5_students.py`) are kept out because they encode the eval gold; their hashes are in FREEZE-v45-gold-fin5.sha256.
