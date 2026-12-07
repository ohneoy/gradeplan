"""학기 평균 평점 및 누적 평점 계산 모듈."""

import math
from dataclasses import dataclass
from typing import Final

# 4.5 만점 체계 등급별 평점 매핑 테이블
GRADE_POINTS: Final[dict[str, float]] = {
    "A+": 4.5,
    "A0": 4.0,
    "B+": 3.5,
    "B0": 3.0,
    "C+": 2.5,
    "C0": 2.0,
    "D+": 1.5,
    "D0": 1.0,
    "F": 0.0,
}

# 평점 산출에서 제외되는 P/F 과목 등급 목록
PASS_FAIL_GRADES: Final[set[str]] = {"P"}

# 학점 및 평점 기준 상수
MIN_CREDIT: Final[int] = 1
MAX_CREDIT: Final[int] = 4
MIN_GPA: Final[float] = 0.0
MAX_GPA: Final[float] = 4.5


@dataclass
class Course:
    """과목 정보를 담는 데이터 클래스."""

    name: str
    credits: int
    grade: str


def _validate_course(course: Course) -> str | None:
    """단일 과목의 학점(1~4 정수) 및 성적 유효성을 검증한다."""
    if not isinstance(course.name, str):
        return "과목명은 문자열이어야 합니다."
    if not course.name.strip():
        return "과목명은 공백일 수 없습니다."
    if isinstance(course.credits, str):
        return f"과목 '{course.name}'의 학점은 정수여야 하며, 문자열은 입력할 수 없습니다. (입력값: '{course.credits}')"
    if not isinstance(course.credits, int) or isinstance(course.credits, bool):
        return f"과목 '{course.name}'의 학점은 정수여야 합니다. (입력값: {course.credits})"
    if not (MIN_CREDIT <= course.credits <= MAX_CREDIT):
        return (
            f"과목 '{course.name}'의 학점은 {MIN_CREDIT}~{MAX_CREDIT}점 사이여야 합니다. "
            f"(입력값: {course.credits})"
        )
    if not isinstance(course.grade, str):
        return f"과목 '{course.name}'의 성적 등급은 문자열이어야 합니다."
    if course.grade not in GRADE_POINTS and course.grade not in PASS_FAIL_GRADES:
        return f"과목 '{course.name}'의 성적 등급이 올바르지 않습니다. (입력값: '{course.grade}')"
    return None


def calculate_semester_gpa(courses: list[Course]) -> tuple[float | None, int, str]:
    """수강 과목 목록을 바탕으로 (학기 평점, 인정 학점, 안내 메시지)를 계산하여 반환한다."""
    if not isinstance(courses, list):
        return None, 0, "과목 목록은 리스트 형태여야 합니다."

    seen_names: set[str] = set()
    for course in courses:
        if not isinstance(course, Course):
            return None, 0, "과목 데이터는 Course 객체여야 합니다."
        error_msg = _validate_course(course)
        if error_msg:
            return None, 0, error_msg
        normalized_name = course.name.strip()
        if normalized_name in seen_names:
            return None, 0, f"동일한 과목이 중복 입력되었습니다: '{normalized_name}'"
        seen_names.add(normalized_name)

    total_points = 0.0
    graded_credits = 0
    for course in courses:
        if course.grade in PASS_FAIL_GRADES:
            continue
        graded_credits += course.credits
        total_points += GRADE_POINTS[course.grade] * course.credits

    if graded_credits == 0:
        return None, 0, "계산 대상 학점이 0학점입니다."

    gpa = total_points / graded_credits
    if not math.isfinite(gpa) or gpa > MAX_GPA:
        return None, 0, f"학기 평점은 {MAX_GPA}점을 초과할 수 없습니다."
    return gpa, graded_credits, "학기 평점 계산이 완료되었습니다."


def _validate_cumulative_inputs(
    prev_gpa: float, prev_credits: int, this_gpa: float, this_credits: int
) -> str | None:
    """누적 평점 계산을 위한 입력값의 타입과 값 범위를 검증한다."""
    if isinstance(prev_gpa, str) or isinstance(this_gpa, str):
        return "평점은 숫자여야 하며, 문자열은 입력할 수 없습니다."
    if isinstance(prev_credits, str) or isinstance(this_credits, str):
        return "학점은 정수여야 하며, 문자열은 입력할 수 없습니다."
    if not isinstance(prev_gpa, (int, float)) or isinstance(prev_gpa, bool):
        return "기존 평점은 숫자형이어야 합니다."
    if not isinstance(this_gpa, (int, float)) or isinstance(this_gpa, bool):
        return "이번 학기 평점은 숫자형이어야 합니다."
    if not math.isfinite(prev_gpa) or not math.isfinite(this_gpa):
        return "평점은 유한한 숫자여야 합니다."
    if not isinstance(prev_credits, int) or isinstance(prev_credits, bool):
        return "기존 학점은 정수형이어야 합니다."
    if not isinstance(this_credits, int) or isinstance(this_credits, bool):
        return "이번 학기 학점은 정수형이어야 합니다."
    if prev_credits < 0 or this_credits < 0:
        return "이수 학점은 음수일 수 없습니다."
    if not (MIN_GPA <= prev_gpa <= MAX_GPA):
        return f"기존 평점은 {MIN_GPA}~{MAX_GPA}점 사이여야 합니다. (입력값: {prev_gpa})"
    if not (MIN_GPA <= this_gpa <= MAX_GPA):
        return f"이번 학기 평점은 {MIN_GPA}~{MAX_GPA}점 사이여야 합니다. (입력값: {this_gpa})"
    return None


def calculate_cumulative_gpa(
    prev_gpa: float, prev_credits: int, this_gpa: float, this_credits: int
) -> tuple[float | None, int, str]:
    """기존 성적과 이번 학기 성적으로 (누적 평점, 총 인정 학점, 안내 메시지)를 계산하여 반환한다."""
    error_msg = _validate_cumulative_inputs(prev_gpa, prev_credits, this_gpa, this_credits)
    if error_msg:
        return None, 0, error_msg

    total_credits = prev_credits + this_credits
    if total_credits == 0:
        return None, 0, "총 이수 학점이 0학점입니다."

    total_points = (prev_gpa * prev_credits) + (this_gpa * this_credits)
    cumulative_gpa = total_points / total_credits
    if not math.isfinite(cumulative_gpa) or cumulative_gpa > MAX_GPA:
        return None, 0, f"누적 평점은 {MAX_GPA}점을 초과할 수 없습니다."

    return cumulative_gpa, total_credits, "누적 평점 계산이 완료되었습니다."
