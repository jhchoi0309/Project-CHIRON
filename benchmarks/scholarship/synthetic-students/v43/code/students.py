"""50 synthetic students for the tuning notices (tuning-v2).

Each tuning notice gets a target student built from its gold conditions
(ELIGIBLE where the notice allows it, otherwise CONDITIONAL / near-eligible)
and, for the 15 notices with a positive answer, a boundary student that
differs from the target in exactly one fact. Fifteen more students have
varied backgrounds and no target notice.
"""

import copy

CHECK_KEYS = [
    "basic_livelihood", "near_poor", "disability", "national_merit", "multicultural",
    "single_parent", "north_korean", "welfare_facility", "national_scholarship", "discipline",
    "f_grade", "other_scholarship", "employed", "full_time", "freshman", "sibling_same_school",
    "graduating", "leave_planned", "remote_university", "domestic_degree", "school_recommended",
    "within_regular_terms", "adopted", "credit_bank",
    "returning_student", "staff_family", "alumni_same_school", "self_reliance_youth",
]


def base(sid, background, **over):
    checks = {k: False for k in CHECK_KEYS}
    checks.update(
        domestic_degree=True, within_regular_terms=True, full_time=True,
        national_scholarship=True, guardian_residence=("수원시", 10),
        hometown_school="수원시", volunteer_hours=0,
    )
    s = {
        "id": sid, "background": background,
        "institution": "인천대학교", "institution_type": "university",
        "education_level": "undergraduate", "enrollment": "enrolled", "year": 2,
        "major": "경영학과", "citizenship": "KR", "age": 21,
        "gpa": {"previous_term": "3.5", "cumulative": "3.4"}, "gpa_scale": "4.5",
        "credits": {"previous_term": 15}, "percentile": {"previous_term": 80},
        "aid_bracket": 6, "multichild": False, "entry_type": "regular", "regular_semester_exceeded": False,
        "registered_semesters": 3, "residence": ["경기도 수원시", 60], "checks": checks,
    }
    for key, value in over.items():
        if key == "checks":
            s["checks"].update(value)
        else:
            s[key] = value
    return s


def variant(student, sid, background, **over):
    out = copy.deepcopy(student)
    out["id"], out["background"] = sid, background
    for key, value in over.items():
        if key == "checks":
            out["checks"].update(value)
        else:
            out[key] = value
    return out


T = {}  # notice id -> (target, boundary or None)

t = base("s01", "총신대 3학년, 기초생활수급 가구, 국가장학금 신청, 징계 없음",
         institution="총신대학교", year=3, credits={"previous_term": 18},
         checks={"basic_livelihood": True})
T["tune-csu-campus-2027-1"] = (t, variant(t, "s02", "총신대 3학년, 기초생활수급 가구지만 재학 중 징계 이력", checks={"discipline": True}))

t = base("s03", "강화군 거주 4년, 보호자도 강화군 5년, 지원구간 3구간, 성적 백분위 85",
         residence=["인천광역시 강화군", 48], aid_bracket=3, age=22,
         percentile={"previous_term": 85}, checks={"guardian_residence": ("강화군", 5), "hometown_school": "강화군"})
T["tune-ganghwa-tuition-2026-2"] = (t, variant(t, "s04", "강화군 출신, 지원구간 9구간(고소득), 다자녀 아님", aid_bracket=9))

t = base("s05", "한림대 2학년, 국가유공자 자녀, 다른 장학금 없음", institution="한림대학교",
         checks={"national_merit": True})
T["tune-hallym-campus-2027-1"] = (t, variant(t, "s06", "한림대 국가유공자 자녀, 외부 장학금으로 등록금 초과 수혜", checks={"other_scholarship": True}))

t = base("s07", "한림대 3학년, 봉사 20시간, 평점 3.5/4.5, 15학점", institution="한림대학교", year=3,
         checks={"volunteer_hours": 20})
T["tune-hallym-rotary-2026"] = (t, variant(t, "s08", "한림대 3학년, 성적은 좋지만 봉사 이력 없음", checks={"volunteer_hours": 0}))

t = base("s09", "한신대 일반대학원 석사, 직전학기 9학점, 평점 3.8/4.5", institution="한신대학교",
         education_level="graduate", year=1, gpa={"previous_term": "3.8", "cumulative": "3.8"},
         credits={"previous_term": 9})
T["tune-hanshin-grad-2027-1"] = (t, variant(t, "s10", "한신대 학부 4학년(대학원생 아님)", education_level="undergraduate", year=4))

t = base("s11", "화성시 2년 거주, 지원구간 4구간 학부생", residence=["경기도 화성시", 24], aid_bracket=4,
         checks={"guardian_residence": ("화성시", 2)})
T["tune-hwaseong-kkumdream-2026"] = (t, variant(t, "s12", "지원구간 4구간이지만 본인·보호자 모두 서울 거주",
                                                residence=["서울특별시 은평구", 24], checks={"guardian_residence": ("은평구", 10)}))

t = base("s13", "4년제 2학년 1학기(등록 3학기), 평점 3.6/4.5", registered_semesters=3, gpa={"previous_term": "3.6", "cumulative": "3.6"})
T["tune-inha-ilju-2026"] = (t, variant(t, "s14", "4년제 3학년(등록 5학기), 평점 3.6/4.5", registered_semesters=5, year=3))

t = base("s15", "인제군 거주 기초생활수급 가구 재학생, 평점 3.0/4.5", residence=["강원특별자치도 인제군", 120],
         gpa={"previous_term": "3.0", "cumulative": "3.0"},
         checks={"basic_livelihood": True, "guardian_residence": ("인제군", 10)})
T["tune-inje-lowincome-2026-2"] = (t, variant(t, "s16", "인제군 수급 가구지만 직장 재직 중인 학생", checks={"employed": True}))

t = base("s17", "건국대 3학년, 평점 3.6/4.5, 15학점", institution="건국대학교", year=3,
         gpa={"previous_term": "3.6", "cumulative": "3.5"})
T["tune-konkuk-daelimsuam-2026"] = (t, variant(t, "s18", "건국대 3학년, 직전학기 9학점만 이수", credits={"previous_term": 9}))

t = base("s19", "고려대 경영대학원 Full-time 석사, 평점 4.2/4.5, 9학점, 미재직", institution="고려대학교",
         education_level="graduate", year=1, gpa={"previous_term": "4.2", "cumulative": "4.2"},
         credits={"previous_term": 9})
T["tune-korea-kubs-ta-2026-1"] = (t, variant(t, "s20", "고려대 경영대학원 석사, 회사 재직(고용보험 가입)", checks={"employed": True}))

t = base("s21", "부경대 국가유공자 본인(전역 후 복학)", institution="국립부경대학교", age=26,
         checks={"national_merit": True})
T["tune-pknu-special-2026-2"] = (t, variant(t, "s22", "부산대 국가유공자 본인(부경대생 아님)", institution="부산대학교"))

t = base("s23", "서울 소재 대학 1학년 신입생, 차상위계층", year=1, institution="서울시립대학교",
         residence=["서울특별시 동대문구", 200], checks={"near_poor": True, "freshman": True})
T["tune-seoulfuture-chungchun-2026"] = (t, variant(t, "s24", "서울 소재 대학 1학년, 저소득 해당 없음", checks={"near_poor": False}))

t = base("s25", "동명대 대학원 전일제 석사, 평점 3.4/4.5", institution="동명대학교", education_level="graduate",
         year=1, gpa={"previous_term": "3.4", "cumulative": "3.4"})
T["tune-tu-gradschol-2025-2"] = (t, variant(t, "s26", "동명대 대학원 전일제 석사, 평점 2.8/4.5",
                                             gpa={"previous_term": "2.8", "cumulative": "2.8"}))

t = base("s27", "울진군 부모 5년 거주, 22세 비재직 대학생, 평점 3.5", age=22,
         checks={"guardian_residence": ("울진군", 5)})
T["tune-uljin-univ-2026"] = (t, variant(t, "s28", "울진군 부모 거주, 방송통신대학 재학", checks={"remote_university": True}))

t = base("s29", "연세대 공과대학 석사 2학기, 평점 3.9/4.5, 타 장학금·재직 없음", institution="연세대학교",
         education_level="graduate", year=1, major="기계공학과", gpa={"previous_term": "3.9", "cumulative": "3.9"})
T["tune-yonsei-bkeng-2026-2"] = (t, variant(t, "s30", "연세대 공대 석사, 국가연구장학금 수혜 중", checks={"other_scholarship": True}))

# Notices whose gold keeps a qualitative or unsupported condition: near-eligible only.
NEAR = {
    "tune-dongjin-chem-2026": base("s31", "화학공학 석사과정, 평점 4.0/4.5, 다른 장학금 없음", education_level="graduate",
                                   major="화학공학과", institution="한양대학교", gpa={"previous_term": "4.0", "cumulative": "4.0"}),
    "tune-hallym-work-2026-2": base("s32", "한림대 2학년 정규학기, 평점 3.2/4.5", institution="한림대학교",
                                    gpa={"previous_term": "3.2", "cumulative": "3.2"}),
    "tune-paju-happy-2026-2": base("s33", "파주시 출신, 부모 파주 10년 거주, 국내대학 재학", residence=["경기도 파주시", 240],
                                   checks={"guardian_residence": ("파주시", 10), "hometown_school": "파주시"}),
    "tune-ponychung-housing-2026": base("s34", "부산 출신 서울 자취생, 지원구간 3구간, 누적 3.8/4.5", residence=["부산광역시 해운대구", 240],
                                        aid_bracket=3, gpa={"previous_term": "3.8", "cumulative": "3.8"}),
    "tune-snu-sungryun-2026-2": base("s35", "서울대 공대 2학년, 누적 4.0/4.3, 지원구간 4구간", institution="서울대학교",
                                     gpa={"previous_term": "4.0", "cumulative": "4.0"}, gpa_scale="4.3", aid_bracket=4,
                                     major="전기정보공학부"),
}

OTHERS = [
    base("s36", "베트남 국적 대학원 유학생, TOPIK 4급", citizenship="VN", education_level="graduate",
         institution="동명대학교", gpa={"previous_term": "3.6", "cumulative": "3.6"}),
    base("s37", "휴학 중인 3학년, 군 복무 마치고 복학 예정", enrollment="leave", year=3, age=24),
    base("s38", "고소득 가구(10구간), 평점 4.4/4.5 성적 최우수", aid_bracket=10,
         gpa={"previous_term": "4.4", "cumulative": "4.3"}, percentile={"previous_term": 99}),
    base("s39", "평점 1.8/4.5로 학사경고 직전, 지원구간 2구간", aid_bracket=2,
         gpa={"previous_term": "1.8", "cumulative": "2.1"}, percentile={"previous_term": 20}),
    base("s40", "한림대 신입생 1학년 1학기", institution="한림대학교", year=1, checks={"freshman": True}),
    base("s41", "등록 장애인 학생, 국가장학금 대상, 한림대", institution="한림대학교", checks={"disability": True}),
    base("s42", "북한이탈주민 학생, 부경대 2학년", institution="국립부경대학교", checks={"north_korean": True},
         gpa={"previous_term": "2.9", "cumulative": "2.9"}),
    base("s43", "다문화가정 학생, 총신대 2학년, 국가장학금 신청", institution="총신대학교",
         checks={"multicultural": True}, credits={"previous_term": 18}),
    base("s44", "직장 다니며 야간 특수대학원 재학(4대보험 가입)", education_level="graduate", age=33,
         institution="동명대학교", checks={"employed": True, "full_time": False}),
    base("s45", "만 36세 늦깎이 대학생, 울진군 본인 거주 3년", age=36, residence=["경상북도 울진군", 36],
         checks={"guardian_residence": ("울진군", 1)}),
    base("s46", "방송통신대학 재학 직장인", institution="한국방송통신대학교", checks={"remote_university": True, "employed": True}),
    base("s47", "학교장 추천을 받은 3학년, 평점 4.1/4.5", year=3, checks={"school_recommended": True},
         gpa={"previous_term": "4.1", "cumulative": "4.0"}),
    base("s48", "한부모가정, 지원구간 1구간, 졸업 예정 4학년", year=4, aid_bracket=1,
         checks={"single_parent": True, "graduating": True}, registered_semesters=8),
    base("s49", "형제가 같은 학교(한림대) 재학, 다자녀 가구", institution="한림대학교", multichild=True,
         checks={"sibling_same_school": True}),
    base("s50", "봉사 120시간, 아동복지시설 출신 자립준비 학생, 부경대", institution="국립부경대학교",
         checks={"welfare_facility": True, "volunteer_hours": 120}),
]


for _i, _s in enumerate(OTHERS):
    # vary the term position so the pool is not one cohort
    _s["registered_semesters"] = 2 * _s["year"] + (_i % 2)
for _s in NEAR.values():
    _s["registered_semesters"] = 2 * _s["year"]


def all_students():
    out = []
    for target, boundary in T.values():
        out += [target, boundary]
    out += list(NEAR.values()) + OTHERS
    return sorted(out, key=lambda s: s["id"])
