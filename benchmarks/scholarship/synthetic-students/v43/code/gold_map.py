"""Hand-reviewed mapping of tuning-v2 gold leaves to self-check / robust-GPA leaves.

The gold mapping is written by hand (reviewed line by line); the prediction side
uses the conservative automatic mapper in ``catalog.py``. Texts not listed here
stay as they are (notice-specific ``[본인확인]``, ``[정성]``, ``[미지원]``).
"""


def C(key, **extra):
    return {"kind": "check", "value": key, **extra}


def NOT(node):
    return {"operator": "not", "conditions": [node]}


def ANY(*nodes):
    return {"operator": "any", "conditions": list(nodes)}


def ALL(*nodes):
    return {"operator": "all", "conditions": list(nodes)}


def G(value, period="previous_term", scale=None):
    leaf = {"kind": "gpa_robust", "value": value, "period": period}
    if scale:
        leaf["scale"] = scale
    return leaf


LOW = ANY(C("basic_livelihood"), C("near_poor"))
U = "[본인확인] "

MAP = {
    # csu
    U + "2027학년도 1학기 기준 정규학기 8학기 이내인 재학생 또는 복학 예정자": C("within_regular_terms"),
    U + "재학 중 징계 받은 사실(학사경고 제외)": C("discipline"),
    U + "기초생활수급자 또는 차상위계층": LOW,
    U + "2027-1 한국장학재단 국가장학금 신청": C("national_scholarship"),
    U + "다문화가정": C("multicultural"),
    U + "한부모가정": C("single_parent"),
    U + "장애인으로 등록된 학생": C("disability"),
    U + "직전학기 미취득학점(F) 없음": NOT(C("f_grade")),
    U + "2026-2학기 중 40시간 이상 또는 2026년 6~8월 중 80시간 이상 봉사": C("volunteer_hours", hours=40),
    U + "국가유공자 본인 및 자녀": C("national_merit"),
    U + "북한이탈주민": C("north_korean"),
    U + "본교 학부 2명 이상 가족 재학(2027-1학기 기준)": C("sibling_same_school"),
    "[미지원] 직전 학기 평점평균 2.5 이상(만점 미기재)": G("2.5"),
    # dongjin
    U + "2026년 2학기 타 재단·기업·지방자치단체 생활비성 장학금 수혜(국가장학금·교내 장학금 제외)": C("other_scholarship"),
    "[미지원] 평점 평균 3.2/4.5 (3.0/4.3) 이상(기간 미기재)": G("3.2", "unspecified", "4.5"),
    "[미지원] 현재 과정 및 직전 과정(석사) 성적이 각각 평점 평균 3.2/4.5 (3.0/4.3) 이상": ALL(
        G("3.2", "unspecified", "4.5"),
        {"kind": "unparsed", "value": U + "직전 과정(석사) 평점 평균 3.2/4.5 이상"},
    ),
    # ganghwa
    U + "강화군 내 중학교 또는 고등학교 3년 재학 후 졸업한 사람": C("hometown_school", region="강화군"),
    U + "(보호자) 공고일 기준 3년 이상 계속하여 강화군에 주민등록이 되어 있거나 현재 군에 주민등록이 되어 있고 과거 합산 10년 이상 주민등록": ANY(
        C("guardian_residence", region="강화군", years=3),
        {"kind": "unparsed", "value": U + "(보호자) 강화군 현재 주민등록 + 과거 합산 10년 이상"},
    ),
    U + "신입생, 편입생, 재입학생의 첫 학기(성적기준 미적용)": C("freshman"),
    U + "「국민기초생활 보장법」에 따른 수급권자, 차상위계층": LOW,
    U + "「장애인복지법」에 따른 장애인(성적기준 미적용)": C("disability"),
    # hallym campus
    U + "법령이 정한 국가유공자 및 자녀": C("national_merit"),
    U + "장애인복지법에 의해 등록된 학생": C("disability"),
    U + "국가장학금 대상자": C("national_scholarship"),
    U + "형제자매가 본교(학부)에 동시에 재학 중": C("sibling_same_school"),
    U + "이중지원대상자(타기관 수혜 장학금, 대출 등으로 등록금 범위 초과자)로 사유 미해소": C("other_scholarship"),
    "[미지원] 2026-2학기 평균평점 2.50 이상(만점 미기재)": G("2.50"),
    # hallym rotary / work
    "[미지원] 직전학기 평점평균 2.60 이상(만점 미기재)": G("2.60"),
    U + "2026년 1월부터 신청기간까지의 봉사시간을 증빙할 수 있는 자": C("volunteer_hours", hours=1),
    U + "정규학기 재학생": C("within_regular_terms"),
    "[미지원] 성적 2.0 이상(기간·만점 미기재)": G("2.0", "unspecified"),
    # hanshin
    "[미지원] 직전학기 평점평균 3.0 이상(외국인 학생은 2.0 이상, 만점 미기재)": ANY(
        G("3.0"), ALL(NOT({"kind": "citizenship", "value": "KR"}), G("2.0"))
    ),
    # hwaseong
    U + "부모·친권자 중 1명이 주민등록상 공고일 기준 1년 이상 화성시 계속 거주": C("guardian_residence", region="화성시", years=1),
    # inha
    "[미지원] 평점평균 3.0 / 4.5 이상(직전학기·누적 미기재)": G("3.0", "unspecified", "4.5"),
    # inje
    U + "공고일 및 신청일 기준 인제군 관내에 주소를 두고 본인 또는 부양의무자 중 한 명 이상 실제 거주": C("guardian_residence", region="인제군", years=0),
    U + "국민기초생활 보장법상 수급자 또는 차상위계층 가구의 자녀": LOW,
    U + "대학생": C("domestic_degree"),
    U + "신입생": C("freshman"),
    U + "재학생": C("domestic_degree"),
    "[미지원] 직전 두 학기의 성적이 평균 2.0 이상(4.5점 환산)": G("2.0", "unspecified", "4.5"),
    U + "원격대학(사이버대학, 방송통신대학)·외국대학 재학생 또는 직장인": ANY(
        C("remote_university"), C("employed"), {"kind": "unparsed", "value": U + "외국대학 재학생"}
    ),
    U + "학점은행제 교육원이나 전문학교": ANY(C("credit_bank"), {"kind": "unparsed", "value": U + "전문학교"}),
    U + "대학 졸업예정자 또는 휴학 예정자": ANY(C("graduating"), C("leave_planned")),
    # konkuk
    "[미지원] 직전 학기 평점 3.0 이상(만점 미기재)": G("3.0"),
    # korea kubs
    U + "Full-Time 박사과정/석박통합과정/석사과정": C("full_time"),
    "[미지원] 직전학기 GPA 혹은 전체 GPA 3.5 이상(만점 미기재)": G("3.5", "any"),
    U + "4대사회보험 가입내역 확인서의 고용보험 미가입": NOT(C("employed")),
    # paju
    U + "주민등록상 부·모인 세대주(부모가 없는 경우 법정 보호자)가 공고일 현재 1년 이상 파주시에 계속 거주": C("guardian_residence", region="파주시", years=1),
    U + "파주시 관내 소재 초·중등학교 졸업(예정)": C("hometown_school", region="파주시"),
    U + "국내대학 재학": C("domestic_degree"),
    # pknu
    U + "수업연한 이내자": C("within_regular_terms"),
    U + "기초생활수급자(본인 명의)": C("basic_livelihood"),
    U + "국가장학금 수혜 예정자": C("national_scholarship"),
    U + "차상위계층": C("near_poor"),
    U + "아동복지시설 출신자": C("welfare_facility"),
    U + "입양된 학생": C("adopted"),
    U + "장애인복지법에 따른 등록 장애인": C("disability"),
    U + "해당학기 가족이 우리대학에 재적 중인 2026학년도 신(편)입생": ALL(C("sibling_same_school"), C("freshman")),
    U + "북한이탈주민(교육지원대상자)": C("north_korean"),
    U + "국가유공자 자녀": C("national_merit"),
    U + "국가유공자 본인(성적 및 수업연한 제한 없음)": C("national_merit"),
    U + "직전학기 기간 중 봉사활동 80시간 이상": C("volunteer_hours", hours=80),
    "[미지원] 직전학기 평점평균 1.75 이상(만점 미기재)": G("1.75"),
    "[미지원] 직전학기 평점평균 1.6 이상(만점 미기재)": G("1.6"),
    "[미지원] 직전학기 평점평균 1.6 이상(만점 미기재, 학점 제한 없음)": G("1.6"),
    "[미지원] 직전학기 평점평균 2.5 이상(만점 미기재)": G("2.5"),
    # ponychung
    "[미지원] 미성년자가 아닌 자": {"kind": "age", "op": "gte", "value": 19, "as_of": "2027-12-31"},
    # seoulfuture
    U + "기초생활수급자": C("basic_livelihood"),
    U + "법정차상위계층": C("near_poor"),
    U + "복지시설 거주(이력)자": C("welfare_facility"),
    # snu
    U + "1년 이내에 휴학·교환학생 예정자": C("leave_planned"),
    # tu
    U + "전일제 학생": C("full_time"),
    U + "직장인 학생(근로자, 사업자)": C("employed"),
    U + "전일제(Full-Time) 학생": C("full_time"),
    U + "국민기초생활보장 수급대상자": C("basic_livelihood"),
    U + "차상위계급 수급대상자": C("near_poor"),
    "[미지원] 직전학기 성적 3.0 이상(만점 미기재)": G("3.0"),
    "[미지원] 직전학기 성적 4.0 이상(만점 미기재)": G("4.0"),
    # uljin
    U + "만 34세 이하이며 직장인이 아닌 대학생": ALL(
        {"kind": "age", "op": "lte", "value": 34, "as_of": "2027-12-31"}, NOT(C("employed"))
    ),
    U + "만 34세 초과 대학생 또는 직장인 대학생": ANY(
        {"kind": "age", "op": "gte", "value": 35, "as_of": "2027-12-31"}, C("employed")
    ),
    U + "부 또는 모(부모가 없는 경우 보호자)가 공고일(2026. 7. 8.) 기준 2년 이상 울진군에 주민등록·실거주": C("guardian_residence", region="울진군", years=2),
    U + "기초생활수급자 또는 의료급여수급자(차상위 등)": LOW,
    # 원문: "학생 본인만 울진군에 주소를 둔 경우라도 단독세대, 조손가정, 소년소녀가장 등" -> 본인 주소가 울진군이어야 함
    U + "단독세대, 조손가정, 소년소녀가장 등으로 거주사실 확인 및 증빙서류 제출": ALL(
        {"kind": "residency_months", "op": "gte", "value": 1, "region": "경상북도 울진군"},
        {"kind": "unparsed", "value": U + "단독세대, 조손가정, 소년소녀가장 등으로 거주사실 확인 및 증빙서류 제출"},
    ),
    U + "사이버대학, 방송통신대학, 인터넷학점은행제 대학": ANY(C("remote_university"), C("credit_bank")),
    # v4.2 profile additions
    U + "본교 학부 및 대학원 졸업자": C("alumni_same_school"),
    U + "자립준비청년": C("self_reliance_youth"),
    # yonsei
    U + "국가연구장학금·우수외국인장학금·학석사연계장학금·정부초청·기타 외부장학금 등 타 장학금 수혜자": C("other_scholarship"),
    U + "4대보험 직장가입자": C("employed"),
}


def map_gold(node):
    if "kind" in node:
        if node.get("kind") == "unparsed" and node["value"] in MAP:
            return MAP[node["value"]]
        return node
    return {**node, "conditions": [map_gold(c) for c in node["conditions"]]}
