"""합성 학생 프로필 7종. 실제 학생 정보가 아니다.

기준 학기는 2026-2. 학자금 지원구간은 2026-2학기 값만 가진다.
평점은 모두 4.5 만점, 직전학기(previous_term) 기준이다.
규약 C1: 대학 게시판 공고의 '본교 재학생' 요건은 프로필이 그 대학 소속이라고 가정한다.
"""

PROFILES = {
    "lowinc_y3": {
        "education_level": "undergraduate", "enrollment": "enrolled", "year": 3, "major": "경제학과",
        "financial_context": {
            "gpa": {"previous_term": {"value": "3.7", "scale": "4.5"}},
            "credits": {"previous_term": 15},
            "aid_bracket": {"value": 3, "term": "2026-2"},
            "multichild": False, "work_available": True,
            "residence": {"region": "광주광역시", "basis": "resident_registration"},
        },
    },
    "midinc_y2": {
        "education_level": "undergraduate", "enrollment": "enrolled", "year": 2, "major": "기계공학과",
        "financial_context": {
            "gpa": {"previous_term": {"value": "3.2", "scale": "4.5"}},
            "credits": {"previous_term": 12},
            "aid_bracket": {"value": 6, "term": "2026-2"},
            "multichild": True, "work_available": True,
            "residence": {"region": "서울특별시", "basis": "resident_registration"},
        },
    },
    "highinc_y4": {
        "education_level": "undergraduate", "enrollment": "enrolled", "year": 4, "major": "컴퓨터공학과",
        "financial_context": {
            "gpa": {"previous_term": {"value": "4.1", "scale": "4.5"}},
            "credits": {"previous_term": 18},
            "aid_bracket": {"value": 10, "term": "2026-2"},
            "multichild": False, "work_available": False,
            "residence": {"region": "충청남도", "basis": "resident_registration"},
        },
    },
    "lowgpa_y1": {
        "education_level": "undergraduate", "enrollment": "enrolled", "year": 1, "major": "국어국문학과",
        "financial_context": {
            "gpa": {"previous_term": {"value": "2.3", "scale": "4.5"}},
            "credits": {"previous_term": 9},
            "aid_bracket": {"value": 2, "term": "2026-2"},
            "multichild": False, "work_available": True,
            "residence": {"region": "인천광역시", "basis": "resident_registration"},
        },
    },
    "leave_y3": {
        "education_level": "undergraduate", "enrollment": "leave", "year": 3, "major": "경제학과",
        "financial_context": {
            "gpa": {"previous_term": {"value": "3.9", "scale": "4.5"}},
            "credits": {"previous_term": 15},
            "aid_bracket": {"value": 4, "term": "2026-2"},
            "multichild": False, "work_available": True,
            "residence": {"region": "서울특별시", "basis": "resident_registration"},
        },
    },
    "grad_m1": {
        "education_level": "graduate", "enrollment": "enrolled", "year": 1, "major": "화학과",
        "financial_context": {
            "gpa": {"previous_term": {"value": "4.0", "scale": "4.5"}},
            "credits": {"previous_term": 9},
            "aid_bracket": {"value": 5, "term": "2026-2"},
            "multichild": False, "work_available": True,
            "residence": {"region": "대전광역시", "basis": "resident_registration"},
        },
    },
    "unknown": {},
}
