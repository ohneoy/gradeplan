"""목표 학점 역산 모듈."""

from dataclasses import dataclass
from typing import Final

DEFAULT_MAX_GPA: Final[float] = 4.5
STATUS_ACHIEVABLE: Final[str] = "가능"
STATUS_UNACHIEVABLE: Final[str] = "달성 불가"
STATUS_ALREADY_ACHIEVED: Final[str] = "이미 달성"
STATUS_ERROR: Final[str] = "오류"


@dataclass
class GoalResult:
    """목표 학점 역산 결과 데이터 클래스."""

    required_gpa: float | None
    status: str
    message: str
    is_achievable: bool


def format_gpa(gpa: float | None) -> str:
    """평점을 화면 표시용으로 소수점 둘째 자리까지 반올림해 서식화한다."""
    if gpa is None:
        return "-"
    return f"{gpa:.2f}"


def _validate_inputs(
    prev_gpa: float,
    prev_credits: float,
    this_credits: float,
    target: float,
    max_gpa: float,
) -> str | None:
    """역산에 필요한 입력값의 유효성을 검증한다."""
    if this_credits <= 0:
        return "이번 학기 이수 예정 학점은 0보다 커야 합니다."
    if prev_credits < 0 or this_credits < 0 or prev_gpa < 0 or target < 0:
        return "학점과 평점은 0 이상이어야 합니다."
    if target > max_gpa:
        return f"목표 평점이 만점({max_gpa})을 초과할 수 없습니다."
    return None


def _calculate_required_value(
    prev_gpa: float,
    prev_credits: float,
    this_credits: float,
    target: float,
) -> float:
    """역산 공식에 따라 필요한 이번 학기 평점을 계산한다."""
    total_credits = prev_credits + this_credits
    return ((target * total_credits) - (prev_gpa * prev_credits)) / this_credits


def required_gpa(
    prev_gpa: float,
    prev_credits: float,
    this_credits: float,
    target: float,
    max_gpa: float = DEFAULT_MAX_GPA,
) -> GoalResult:
    """목표 누적 평점을 달성하기 위해 이번 학기에 필요한 평균 평점을 계산한다."""
    error_msg = _validate_inputs(
        prev_gpa, prev_credits, this_credits, target, max_gpa
    )
    if error_msg:
        return GoalResult(None, STATUS_ERROR, error_msg, False)

    req = _calculate_required_value(
        prev_gpa, prev_credits, this_credits, target
    )

    if req > max_gpa:
        msg = f"현재 조건에서 달성 어려움 (필요 평점: {req:.2f})"
        return GoalResult(req, STATUS_UNACHIEVABLE, msg, False)

    if req <= 0.0:
        msg = f"이미 달성 가능한 목표입니다 (필요 평점: {req:.2f})"
        return GoalResult(req, STATUS_ALREADY_ACHIEVED, msg, True)

    msg = f"이번 학기에 평균 {req:.2f}점 이상을 취득해야 합니다."
    return GoalResult(req, STATUS_ACHIEVABLE, msg, True)
