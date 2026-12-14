"""Self-check catalog: common applicant facts a student states once at sign-up.

A ``[본인확인]`` item from a notice maps to one catalog key (or an ``any`` of
keys) when its text matches; anything else stays a notice-specific item that
the student confirms per notice (CONDITIONAL).
"""

import re

# key -> Korean question shown to the student
CATALOG = {
    "basic_livelihood": "기초생활수급자(본인 또는 가구)입니까?",
    "near_poor": "차상위계층입니까?",
    "disability": "등록 장애인입니까?",
    "national_merit": "국가유공자 본인 또는 자녀입니까?",
    "multicultural": "다문화가정입니까?",
    "single_parent": "한부모가정입니까?",
    "north_korean": "북한이탈주민(또는 자녀)입니까?",
    "welfare_facility": "아동복지시설 등 복지시설 거주(출신)입니까?",
    "national_scholarship": "이번 학기 국가장학금을 신청(수혜 예정)했습니까?",
    "discipline": "재학 중 징계를 받은 적이 있습니까?",
    "f_grade": "직전 학기에 F(미취득) 학점이 있습니까?",
    "other_scholarship": "이번 학기 다른 기관 장학금을 받고 있습니까?",
    "employed": "직장(4대보험 직장가입자)에 재직 중입니까?",
    "full_time": "전일제(Full-time) 학생입니까?",
    "freshman": "이번 학기 신입생입니까?",
    "sibling_same_school": "형제자매·가족이 같은 학교에 재학 중입니까?",
    "graduating": "이번 학기 졸업 예정입니까?",
    "leave_planned": "휴학 또는 교환학생 예정입니까?",
    "remote_university": "원격대학(사이버·방송통신)·학점은행제 소속입니까?",
    "domestic_degree": "국내 정규 학위과정(대학) 재학생입니까?",
    "school_recommended": "학교(총장·학과·지도교수) 추천을 받을 수 있습니까?",
    "within_regular_terms": "정규학기(수업연한) 이내입니까?",
    "adopted": "입양된 학생입니까?",
}

_ANY_LIVELIHOOD = ("basic_livelihood", "near_poor")

RULES = [
    # (pattern, keys) -- first match wins; several keys mean "any"
    (r"(기초생활|수급자|수급권자|의료급여).*(차상위)|(차상위).*(기초생활|수급자)", _ANY_LIVELIHOOD),
    (r"기초생활|수급자|수급권자|의료급여", ("basic_livelihood",)),
    (r"차상위", ("near_poor",)),
    (r"장애", ("disability",)),
    (r"유공자", ("national_merit",)),
    (r"다문화", ("multicultural",)),
    (r"한부모", ("single_parent",)),
    (r"북한이탈", ("north_korean",)),
    (r"복지시설", ("welfare_facility",)),
    (r"입양", ("adopted",)),
    (r"국가장학금\s*(신청|대상|수혜)", ("national_scholarship",)),
    (r"징계", ("discipline",)),
    (r"(F|미취득학점).*(없음|없을)", ("f_grade",)),
    (r"타\s*(재단|기관|장학)|외부장학|이중지원|타 장학금", ("other_scholarship",)),
    (r"직장인|재직자|직장가입|고용보험", ("employed",)),
    (r"전일제|Full[- ]?Time", ("full_time",)),
    (r"형제자매|가족.*(재학|재적)|2인 이상 가족|2명 이상 가족", ("sibling_same_school",)),
    (r"졸업\s*예정", ("graduating",)),
    (r"휴학.*예정|교환학생 예정", ("leave_planned",)),
    (r"원격대학|사이버대학|방송통신|학점은행", ("remote_university",)),
    (r"정규학기 재학생|수업연한 이내|정규학기.*이내", ("within_regular_terms",)),
    (r"^(대학생|재학생|국내대학 재학)$", ("domestic_degree",)),
    (r"신입생$|^신입생", ("freshman",)),
]
# "F 없음" style items are negative facts: met when the student has no F.
NEGATIVE = {"f_grade"}


_RISKY = re.compile(r"아닌|않|미가입|없|제외|불가|미만|초과|또는|중 하나|이거나")
_REGION = r"([가-힣]{1,4}[시군])"


def _structured(core):
    """Guardian residence, home-town school and volunteer hours."""
    regions = set(re.findall(_REGION + r"(?:에|\s|$|내|관내)", core))
    years = re.findall(r"(\d+)\s*년\s*이상", core)
    if re.search(r"부|모|보호자|부양의무자|세대주|친권자", core) and len(regions) == 1:
        if len(years) == 1 and "합산" not in core:
            return {"kind": "check", "value": "guardian_residence", "region": regions.pop(), "years": int(years[0])}
    if re.search(r"(초|중|고등|초·중등)학교", core) and "졸업" in core and len(regions) == 1:
        return {"kind": "check", "value": "hometown_school", "region": regions.pop()}
    hours = re.findall(r"봉사\D*?(\d+)\s*시간\s*이상", core)
    if len(hours) == 1:
        return {"kind": "check", "value": "volunteer_hours", "hours": int(hours[0])}
    return None


def map_text(text: str):
    """Return a rule node for a ``[본인확인]`` text, or None when notice-specific.

    Conservative: an item that negates, lists alternatives or carries extra
    qualifiers is left to the student to confirm per notice."""
    core = text.replace("[본인확인]", "").strip()
    pattern0, keys0 = RULES[0]
    if re.search(pattern0, core) and not re.search(r"아닌|않|제외|불가|중 하나", core):
        return {"operator": "any", "conditions": [{"kind": "check", "value": k} for k in keys0]}
    if re.fullmatch(r"(?:직전\s*학기|직전학기)?\s*(?:까지\s*)?(?:미취득학점\s*)?\(?F\)?\s*(?:학점\s*)?없음", core.replace("미취득학점(F)", "F")):
        return {"operator": "not", "conditions": [{"kind": "check", "value": "f_grade"}]}
    if re.search(r"이중지원", core) and not re.search(r"아닌|않|제외", core):
        return {"kind": "check", "value": "other_scholarship"}
    if re.search(r"봉사(시간|활동)[^0-9]*(증빙|실적|이력)", core) and not _RISKY.search(core):
        return {"kind": "check", "value": "volunteer_hours", "hours": 1}
    if _RISKY.search(core):
        return None
    found = _structured(core)
    if found:
        return found
    if re.search(r"소재|출신|과정|이상|이하", core):
        return None
    hits = [keys[0] for pattern, keys in RULES[1:] if re.search(pattern, core)]
    if len(hits) == 1 and hits[0] not in NEGATIVE:
        return {"kind": "check", "value": hits[0]}
    return None
