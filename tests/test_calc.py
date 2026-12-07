"""calc 모듈에 대한 단위 테스트."""

import pytest

from calc import Course, calculate_cumulative_gpa, calculate_semester_gpa


def test_standard_plan_cumulative_example() -> None:
    """기획서 기준 누적 평점 테스트 예시를 검증한다. (기존 3.80/30학점, 이번 약 4.3333/18학점 -> 누적 4.00)"""
    # 손계산: (3.80 * 30 + (13 / 3) * 18) / (30 + 18) = (114.0 + 78.0) / 48 = 192.0 / 48 = 4.00
    this_gpa = 13.0 / 3.0  # 약 4.333333333333333
    gpa, total_credits, message = calculate_cumulative_gpa(
        prev_gpa=3.80, prev_credits=30, this_gpa=this_gpa, this_credits=18
    )

    assert gpa == pytest.approx(4.00)
    assert total_credits == 48
    assert "완료" in message


def test_calculate_semester_gpa_normal() -> None:
    """정상적인 수강 과목 조합의 학기 평점 계산을 검증한다."""
    # 손계산: (3 * 4.5 + 3 * 3.0 + 4 * 4.0) / (3 + 3 + 4) = (13.5 + 9.0 + 16.0) / 10 = 38.5 / 10 = 3.85
    courses = [
        Course(name="자료구조", credits=3, grade="A+"),
        Course(name="운영체제", credits=3, grade="B0"),
        Course(name="알고리즘", credits=4, grade="A0"),
        Course(name="사회봉사", credits=1, grade="P"),  # P 과목 제외
    ]
    gpa, total_credits, message = calculate_semester_gpa(courses)

    assert gpa == pytest.approx(3.85)
    assert total_credits == 10
    assert "완료" in message


def test_calculate_semester_gpa_actual_zero_gpa() -> None:
    """모든 과목이 F 등급으로 실제 평균 평점이 0.0인 경우를 검증한다."""
    # 손계산: (3 * 0.0 + 3 * 0.0) / (3 + 3) = 0.0 / 6 = 0.0
    courses = [
        Course(name="컴퓨터구조", credits=3, grade="F"),
        Course(name="데이터베이스", credits=3, grade="F"),
    ]
    gpa, total_credits, message = calculate_semester_gpa(courses)

    assert gpa is not None
    assert gpa == pytest.approx(0.0)
    assert total_credits == 6
    assert "완료" in message


def test_calculate_semester_gpa_zero_graded_credits() -> None:
    """계산 대상 학점이 0인 경우(전 과목 P) 0.0 평점과 명확히 구분되는지 검증한다."""
    courses = [
        Course(name="채플", credits=1, grade="P"),
        Course(name="진로탐색", credits=2, grade="P"),
    ]
    gpa, total_credits, message = calculate_semester_gpa(courses)

    assert gpa is None
    assert total_credits == 0
    assert "0학점" in message


def test_calculate_semester_gpa_empty_list() -> None:
    """수강 과목 목록이 비어 있는 경우 0학점 오류 메시지를 반환하는지 검증한다."""
    gpa, total_credits, message = calculate_semester_gpa([])

    assert gpa is None
    assert total_credits == 0
    assert "0학점" in message


def test_calculate_semester_gpa_invalid_credits() -> None:
    """이수 학점 제한(1~4 정수)을 벗어난 경우의 오류 처리를 검증한다."""
    # 0학점인 경우
    gpa_zero, credits_zero, msg_zero = calculate_semester_gpa(
        [Course(name="과목1", credits=0, grade="A+")]
    )
    assert gpa_zero is None
    assert credits_zero == 0
    assert "1~4점" in msg_zero

    # 5학점인 경우
    gpa_five, credits_five, msg_five = calculate_semester_gpa(
        [Course(name="과목2", credits=5, grade="A+")]
    )
    assert gpa_five is None
    assert credits_five == 0
    assert "1~4점" in msg_five

    # 정수가 아닌 경우 (타입 불일치 방지)
    gpa_float, credits_float, msg_float = calculate_semester_gpa(
        [Course(name="과목3", credits=2.5, grade="A+")]  # type: ignore[arg-type]
    )
    assert gpa_float is None
    assert credits_float == 0
    assert "정수" in msg_float


def test_calculate_semester_gpa_invalid_grade() -> None:
    """Agents.md에 정의되지 않은 성적 등급이 입력되었을 때 오류 처리를 검증한다."""
    # 정의되지 않은 임의의 문자열
    gpa, total_credits, message = calculate_semester_gpa(
        [Course(name="네트워크", credits=3, grade="Z")]
    )
    assert gpa is None
    assert total_credits == 0
    assert "올바르지 않습니다" in message

    # 소문자나 규격 외 등급 (a+, A, PASS, S 등)
    for invalid_grade in ["a+", "A", "B", "C", "D", "PASS", "S", "NP"]:
        gpa_inv, credits_inv, msg_inv = calculate_semester_gpa(
            [Course(name="테스트과목", credits=3, grade=invalid_grade)]
        )
        assert gpa_inv is None
        assert credits_inv == 0
        assert "올바르지 않습니다" in msg_inv


def test_calculate_semester_gpa_blank_course_name() -> None:
    """공백뿐인 과목명이 입력되었을 때 오류를 반환하는지 검증한다."""
    # 빈 문자열
    gpa_empty, credits_empty, msg_empty = calculate_semester_gpa(
        [Course(name="", credits=3, grade="A+")]
    )
    assert gpa_empty is None
    assert credits_empty == 0
    assert "공백" in msg_empty

    # 공백 문자열
    gpa_space, credits_space, msg_space = calculate_semester_gpa(
        [Course(name="   ", credits=3, grade="A+")]
    )
    assert gpa_space is None
    assert credits_space == 0
    assert "공백" in msg_space


def test_calculate_semester_gpa_duplicate_courses() -> None:
    """동일한 과목 및 앞뒤 공백이 포함된 동일 과목이 중복 입력되었을 때 오류 메시지를 반환하는지 검증한다."""
    # 동일한 과목명
    courses_exact = [
        Course(name="자료구조", credits=3, grade="A+"),
        Course(name="자료구조", credits=3, grade="B0"),
    ]
    gpa_exact, credits_exact, msg_exact = calculate_semester_gpa(courses_exact)
    assert gpa_exact is None
    assert credits_exact == 0
    assert "중복" in msg_exact
    assert "자료구조" in msg_exact

    # 앞뒤 공백을 넣어 다른 과목으로 우회하려는 경우
    courses_whitespace = [
        Course(name="알고리즘", credits=3, grade="A+"),
        Course(name="  알고리즘  ", credits=3, grade="B0"),
    ]
    gpa_ws, credits_ws, msg_ws = calculate_semester_gpa(courses_whitespace)
    assert gpa_ws is None
    assert credits_ws == 0
    assert "중복" in msg_ws
    assert "알고리즘" in msg_ws


def test_calculate_cumulative_gpa_normal() -> None:
    """정상적인 기존 성적과 이번 학기 성적의 누적 평점 계산을 검증한다."""
    # 손계산: (3.50 * 60 + 4.00 * 15) / (60 + 15) = (210.0 + 60.0) / 75 = 270.0 / 75 = 3.60
    gpa, total_credits, message = calculate_cumulative_gpa(
        prev_gpa=3.50, prev_credits=60, this_gpa=4.00, this_credits=15
    )

    assert gpa == pytest.approx(3.60)
    assert total_credits == 75
    assert "완료" in message


def test_calculate_cumulative_gpa_actual_zero() -> None:
    """기존 및 이번 학기 평점이 모두 0.0으로 누적 평점이 실제 0.0인 경우를 검증한다."""
    # 손계산: (0.0 * 15 + 0.0 * 15) / 30 = 0.0 / 30 = 0.0
    gpa, total_credits, message = calculate_cumulative_gpa(
        prev_gpa=0.0, prev_credits=15, this_gpa=0.0, this_credits=15
    )

    assert gpa is not None
    assert gpa == pytest.approx(0.0)
    assert total_credits == 30
    assert "완료" in message


def test_calculate_cumulative_gpa_zero_credits() -> None:
    """총 이수 학점이 0학점인 경우(분모가 0) 오류 메시지를 반환하는지 검증한다."""
    gpa, total_credits, message = calculate_cumulative_gpa(
        prev_gpa=0.0, prev_credits=0, this_gpa=0.0, this_credits=0
    )

    assert gpa is None
    assert total_credits == 0
    assert "0학점" in message


def test_calculate_cumulative_gpa_negative_credits() -> None:
    """누적 평점 계산 시 음수 학점이 입력되었을 때 오류를 반환하고 음수 학점이 나오지 않는지 검증한다."""
    # 기존 학점이 음수인 경우
    gpa_neg_prev, credits_neg_prev, msg_neg_prev = calculate_cumulative_gpa(
        prev_gpa=3.5, prev_credits=-10, this_gpa=4.0, this_credits=15
    )
    assert gpa_neg_prev is None
    assert credits_neg_prev == 0
    assert "음수" in msg_neg_prev

    # 이번 학기 학점이 음수인 경우
    gpa_neg_this, credits_neg_this, msg_neg_this = calculate_cumulative_gpa(
        prev_gpa=3.5, prev_credits=30, this_gpa=4.0, this_credits=-5
    )
    assert gpa_neg_this is None
    assert credits_neg_this == 0
    assert "음수" in msg_neg_this


def test_calculate_cumulative_gpa_exceeding_max_gpa() -> None:
    """평점이 4.5점을 초과하는 입력값에 대해 오류를 반환하고 4.5 초과 결과가 나오지 않도록 검증한다."""
    # 기존 평점이 4.5 초과인 경우
    gpa_high, credits_high, msg_high = calculate_cumulative_gpa(
        prev_gpa=4.8, prev_credits=30, this_gpa=4.0, this_credits=15
    )
    assert gpa_high is None
    assert credits_high == 0
    assert "4.5" in msg_high

    # 이번 학기 평점이 4.5 초과인 경우
    gpa_high_this, credits_high_this, msg_high_this = calculate_cumulative_gpa(
        prev_gpa=4.0, prev_credits=30, this_gpa=5.0, this_credits=15
    )
    assert gpa_high_this is None
    assert credits_high_this == 0
    assert "4.5" in msg_high_this


def test_calculate_with_string_inputs() -> None:
    """문자열 입력 시 예외가 발생하지 않고 오류 메시지를 정상 반환하는지 검증한다."""
    # 과목 학점에 문자열 입력 시
    gpa, credits, msg = calculate_semester_gpa(
        [Course(name="알고리즘", credits="3", grade="A+")]  # type: ignore[arg-type]
    )
    assert gpa is None
    assert credits == 0
    assert "문자열은 입력할 수 없습니다" in msg

    # 누적 평점에 문자열 평점 입력 시
    gpa_str, credits_str, msg_str = calculate_cumulative_gpa(
        prev_gpa="3.5", prev_credits=30, this_gpa=4.0, this_credits=15  # type: ignore[arg-type]
    )
    assert gpa_str is None
    assert credits_str == 0
    assert "문자열은 입력할 수 없습니다" in msg_str

    # 누적 학점에 문자열 학점 입력 시
    gpa_cr_str, credits_cr_str, msg_cr_str = calculate_cumulative_gpa(
        prev_gpa=3.5, prev_credits="30", this_gpa=4.0, this_credits=15  # type: ignore[arg-type]
    )
    assert gpa_cr_str is None
    assert credits_cr_str == 0
    assert "문자열은 입력할 수 없습니다" in msg_cr_str


def test_calculate_with_non_finite_numbers() -> None:
    """NaN, Inf 등 비정상적인 비유한 숫자가 입력되었을 때 오류를 반환하는지 검증한다."""
    # 기존 평점에 NaN 입력 시
    gpa_nan, credits_nan, msg_nan = calculate_cumulative_gpa(
        prev_gpa=float("nan"), prev_credits=30, this_gpa=4.0, this_credits=15
    )
    assert gpa_nan is None
    assert credits_nan == 0
    assert "유한한 숫자" in msg_nan

    # 이번 학기 평점에 Inf 입력 시
    gpa_inf, credits_inf, msg_inf = calculate_cumulative_gpa(
        prev_gpa=3.5, prev_credits=30, this_gpa=float("inf"), this_credits=15
    )
    assert gpa_inf is None
    assert credits_inf == 0
    assert "유한한 숫자" in msg_inf

    # -Inf 입력 시
    gpa_ninf, credits_ninf, msg_ninf = calculate_cumulative_gpa(
        prev_gpa=float("-inf"), prev_credits=30, this_gpa=4.0, this_credits=15
    )
    assert gpa_ninf is None
    assert credits_ninf == 0
    assert "유한한 숫자" in msg_ninf
