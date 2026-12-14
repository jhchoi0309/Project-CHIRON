"""v5.0 skeleton, layer 1: the one fixed table of student fields.

Every notice condition is linked by the model to exactly one field below (or
left unlinked). The code never maps notice wording to a field by itself; it only
checks that a link is well-formed. Later changes go here (the table) or into the
linking principles of the prompt, never into wording rules.

Each yes/no fact has: the question shown to the student, and the subject words
its quote must contain (a link whose quote never names the field is rejected).
"""

# profile fields compared directly by the judge (kind -> allowed values or None)
PROFILE = {
    "institution_name": None, "institution_type": {"university", "college", "graduate_school"},
    "education_level": {"undergraduate", "graduate"},
    "enrollment": {"enrolled", "leave", "graduated", "deferred_graduation", "completed", "expelled"},
    "citizenship": None, "major": None, "year_in": None, "registered_semesters": None,
    "regular_semester_exceeded": {True, False}, "entry_type": {"freshman", "transfer", "readmitted", "regular"},
    "credits": None, "gpa": None, "score_100": None, "percentile": None, "aid_bracket": None,
    "age": None, "region": None, "residency_months": None, "multichild": {True, False},
}

# yes/no facts the student states once (key -> (question, subject words))
FACTS = {
    "basic_livelihood": ("기초생활수급자(본인 또는 가구)입니까?", r"기초생활|수급|의료급여"),
    "near_poor": ("차상위계층입니까?", r"차상위"),
    "disability": ("등록 장애인입니까?", r"장애"),
    "national_merit": ("국가유공자·보훈대상자 본인 또는 자녀입니까?", r"유공자|보훈"),
    "multicultural": ("다문화가정입니까?", r"다문화|외국\s*국적|외국인|귀화"),
    "single_parent": ("한부모가정입니까?", r"한부모"),
    "north_korean": ("북한이탈주민(또는 자녀)입니까?", r"북한\s*이탈|탈북|새터민|귀순"),
    "welfare_facility": ("아동복지시설 등 복지시설 거주(출신)입니까?", r"복지시설|보호시설|양육시설|보호종료|자립준비"),
    "self_reliance_youth": ("자립준비청년(보호종료 아동)입니까?", r"자립준비|보호종료|보호\s*\(?연장|아동복지시설"),
    "adopted": ("입양된 학생입니까?", r"입양"),
    "national_scholarship": ("이번 학기 국가장학금을 신청했습니까?", r"국가장학금"),
    "discipline": ("재학 중 징계를 받은 적이 있습니까?", r"징계"),
    "f_grade": ("직전 학기에 F(또는 N) 학점이 있습니까?", r"F|N|미취득|낙제"),
    "other_scholarship": ("이번 학기 다른 장학금을 받고 있습니까?", r"장학|수혜|이중지원|지원금"),
    "employed": ("직장(4대보험 직장가입자)에 재직 중입니까?", r"직장|재직|근로자|고용보험|4대\s*보험|사업자|취업"),
    "full_time": ("전일제 학생입니까?", r"전일제|[Ff]ull"),
    "freshman": ("이번 학기 신입생입니까?", r"신입|입학\s*예정|첫\s*학기|신\s*·?\s*편입"),
    "sibling_same_school": ("가족(형제자매·부모·배우자)이 같은 학교에 재학 중입니까?", r"형제|자매|가족|남매|부모|배우자|부부"),
    "graduating": ("이번 학기 졸업 예정(졸업학기)입니까?", r"졸업\s*예정|졸업\s*학기|마지막\s*학기"),
    "leave_planned": ("휴학·자퇴·교환학생 예정입니까?", r"휴학|자퇴|교환학생"),
    "remote_university": ("원격대학(사이버·방송통신) 소속입니까?", r"원격|사이버|방송|통신"),
    "credit_bank": ("학점은행제 학습자입니까?", r"학점은행"),
    "returning_student": ("다음 학기 복학 예정입니까?", r"복학"),
    "staff_family": ("본인 또는 부모가 재학 중인 학교의 교직원입니까?", r"교직원|임직원"),
    "alumni_same_school": ("지금 학교의 이전 과정 졸업생입니까?", r"졸업"),
    "domestic_degree": ("국내 정규 학위과정 재학생입니까?", r"대학|재학"),
    "school_recommended": ("학교 추천을 받을 수 있습니까?", r"추천"),
    "within_regular_terms": ("정규학기(수업연한) 이내입니까?", r"정규\s*학기|수업\s*연한|초과|이내"),
    "guardian_residence": ("보호자 거주지와 기간", r"주민|거주|주소"),
    "hometown_school": ("출신 고등학교 지역", r"학교|졸업|출신"),
    "volunteer_hours": ("봉사시간", r"봉사"),
}
KNOWN_CHECKS = set(FACTS)

# the only accepted value of a link's "about" (layer-1 linking principle)
APPLICANT = "applicant"
