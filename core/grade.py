"""학점 계산 및 누적 평점 처리 모듈 (임시 구현)."""

from dataclasses import dataclass
from typing import Final

DEFAULT_MAX_GPA: Final[float] = 4.5

GRADE_POINTS: Final[dict[str, float]] = {
    "A+": 4.5,
    "A0": 4.0,
    "A": 4.0,
    "B+": 3.5,
    "B0": 3.0,
    "B": 3.0,
    "C+": 2.5,
    "C0": 2.0,
    "C": 2.0,
    "D+": 1.5,
    "D0": 1.0,
    "D": 1.0,
    "F": 0.0,
}

PASS_FAIL_GRADES: Final[set[str]] = {"P", "PASS", "S"}


@dataclass
class Course:
    """과목 정보를 나타내는 데이터 클래스."""

    name: str
    credits: float
    grade: str


def is_pass_fail_grade(grade: str) -> bool:
    """P/F 과목 등급 여부를 확인한다."""
    return grade.strip().upper() in PASS_FAIL_GRADES


def get_grade_point(grade: str) -> float | None:
    """등급 문자열에 해당하는 평점을 반환한다."""
    return GRADE_POINTS.get(grade.strip().upper())


def calculate_semester_gpa(courses: list[Course]) -> tuple[float, float, float]:
    """과목 목록을 바탕으로 학기 평점, 평점 반영 학점, 총 학점을 계산한다."""
    weighted_sum: float = 0.0
    gpa_credits: float = 0.0
    total_credits: float = 0.0

    for course in courses:
        total_credits += course.credits
        if is_pass_fail_grade(course.grade):
            continue
        point = get_grade_point(course.grade)
        if point is not None:
            weighted_sum += point * course.credits
            gpa_credits += course.credits

    semester_gpa = weighted_sum / gpa_credits if gpa_credits > 0 else 0.0
    return semester_gpa, gpa_credits, total_credits


def calculate_cumulative_gpa(
    prev_gpa: float,
    prev_credits: float,
    this_gpa: float,
    this_credits: float,
) -> float:
    """기존 성적과 이번 학기 성적을 합산해 전체 누적 평점을 계산한다."""
    total_credits = prev_credits + this_credits
    if total_credits <= 0:
        return 0.0
    total_points = (prev_gpa * prev_credits) + (this_gpa * this_credits)
    return total_points / total_credits
