"""학점 및 성적 계산 모듈 단위 테스트."""

import pytest
from calc import (
    Course,
    calculate_cumulative_gpa,
    calculate_semester_gpa,
    get_grade_point,
)


def test_get_grade_point() -> None:
    """등급 문자열에 대한 평점 매핑 확인 테스트."""
    assert get_grade_point("A+") == 4.5
    assert get_grade_point("A0") == 4.0
    assert get_grade_point("B+") == 3.5
    assert get_grade_point("B0") == 3.0
    assert get_grade_point("C+") == 2.5
    assert get_grade_point("C0") == 2.0
    assert get_grade_point("D+") == 1.5
    assert get_grade_point("D0") == 1.0
    assert get_grade_point("F") == 0.0
    assert get_grade_point("P") is None


def test_calculate_semester_gpa_standard() -> None:
    """학기 평점 기본 계산 테스트."""
    courses = [
        Course(name="과목1", credits=3.0, grade="A+"),  # 3 * 4.5 = 13.5
        Course(name="과목2", credits=3.0, grade="B0"),  # 3 * 3.0 = 9.0
    ]
    # 총점: 22.5 / 6 = 3.75
    sem_gpa, gpa_credits, total_credits = calculate_semester_gpa(courses)
    assert total_credits == 6.0
    assert gpa_credits == 6.0
    assert sem_gpa == pytest.approx(3.75, abs=1e-4)


def test_calculate_semester_gpa_with_pf() -> None:
    """P/F 과목이 포함된 경우 평점 및 분모 학점에서 제외되는지 테스트."""
    courses = [
        Course(name="과목1", credits=3.0, grade="A0"),  # 3 * 4.0 = 12.0
        Course(name="봉사활동", credits=2.0, grade="P"),  # P/F 과목
    ]
    sem_gpa, gpa_credits, total_credits = calculate_semester_gpa(courses)
    assert total_credits == 5.0
    assert gpa_credits == 3.0
    assert sem_gpa == pytest.approx(4.0, abs=1e-4)


def test_calculate_semester_gpa_empty() -> None:
    """과목이 없는 경우 0.0 반환 테스트."""
    sem_gpa, gpa_credits, total_credits = calculate_semester_gpa([])
    assert sem_gpa == 0.0
    assert total_credits == 0.0
    assert gpa_credits == 0.0


def test_calculate_cumulative_gpa() -> None:
    """기존 성적과 이번 학기 성적 합산 누적 평점 계산 테스트."""
    # 기존: 3.50 평점, 30학점 (총점 105)
    # 이번: 4.00 평점, 15학점 (총점 60)
    # 합계: 165 / 45 = 3.6666...
    cum_gpa = calculate_cumulative_gpa(
        prev_gpa=3.50,
        prev_credits=30.0,
        this_gpa=4.00,
        this_credits=15.0,
    )
    assert cum_gpa == pytest.approx(165.0 / 45.0, abs=1e-4)


def test_calculate_cumulative_gpa_zero_credits() -> None:
    """총 이수학점이 0인 경우 0.0 반환 테스트."""
    cum_gpa = calculate_cumulative_gpa(
        prev_gpa=0.0,
        prev_credits=0.0,
        this_gpa=0.0,
        this_credits=0.0,
    )
    assert cum_gpa == 0.0
