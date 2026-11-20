"""목표 학점 역산 기능 단위 테스트."""

import pytest

from core.goal import GoalResult, format_gpa, required_gpa


def test_required_gpa_specification_example() -> None:
    """기획서 및 규칙 기준 테스트: 기존 3.80/30학점, 이번 18학점, 목표 4.00."""
    # 손계산: (4.00 * 48 - 3.80 * 30) / 18 = 78.0 / 18 = 4.333333333333333...
    result: GoalResult = required_gpa(
        prev_gpa=3.80,
        prev_credits=30.0,
        this_credits=18.0,
        target=4.00,
        max_gpa=4.5,
    )

    assert result.status == "가능"
    assert result.is_achievable is True
    assert result.required_gpa == pytest.approx(4.333333333333333)
    assert format_gpa(result.required_gpa) == "4.33"
    assert "4.33" in result.message or "가능" in result.message


def test_required_gpa_exceeds_max_gpa() -> None:
    """경계 케이스: 필요 평점이 만점을 초과하는 경우 (달성 불가)."""
    # 손계산: (4.50 * 40 - 3.00 * 30) / 10 = (180 - 90) / 10 = 9.0
    result: GoalResult = required_gpa(
        prev_gpa=3.00,
        prev_credits=30.0,
        this_credits=10.0,
        target=4.50,
        max_gpa=4.5,
    )

    assert result.status == "달성 불가"
    assert result.is_achievable is False
    assert result.required_gpa == pytest.approx(9.0)
    assert format_gpa(result.required_gpa) == "9.00"
    assert "현재 조건에서 달성 어려움" in result.message or "달성 불가" in result.message


def test_required_gpa_already_achieved_negative() -> None:
    """경계 케이스: 필요 평점이 0 미만인 경우 (이미 달성)."""
    # 손계산: (3.00 * 40 - 4.20 * 30) / 10 = (120 - 126) / 10 = -0.6
    result: GoalResult = required_gpa(
        prev_gpa=4.20,
        prev_credits=30.0,
        this_credits=10.0,
        target=3.00,
        max_gpa=4.5,
    )

    assert result.status == "이미 달성"
    assert result.is_achievable is True
    assert result.required_gpa == pytest.approx(-0.6)
    assert "이미 달성" in result.message


def test_required_gpa_already_achieved_zero() -> None:
    """경계 케이스: 필요 평점이 정확히 0인 경우 (이미 달성)."""
    # 손계산: (3.00 * 40 - 4.00 * 30) / 10 = (120 - 120) / 10 = 0.0
    result: GoalResult = required_gpa(
        prev_gpa=4.00,
        prev_credits=30.0,
        this_credits=10.0,
        target=3.00,
        max_gpa=4.5,
    )

    assert result.status == "이미 달성"
    assert result.is_achievable is True
    assert result.required_gpa == pytest.approx(0.0)
    assert "이미 달성" in result.message


def test_required_gpa_exact_max_gpa() -> None:
    """경계 케이스: 필요 평점이 정확히 만점(4.5)인 경우 (가능)."""
    # 손계산: (4.125 * 40 - 4.00 * 30) / 10 = (165 - 120) / 10 = 4.5
    result: GoalResult = required_gpa(
        prev_gpa=4.00,
        prev_credits=30.0,
        this_credits=10.0,
        target=4.125,
        max_gpa=4.5,
    )

    assert result.status == "가능"
    assert result.is_achievable is True
    assert result.required_gpa == pytest.approx(4.5)


def test_required_gpa_zero_credits_error() -> None:
    """오류 케이스: 이번 학기 학점이 0인 경우 (분모 0 예외 대신 오류 메시지 반환)."""
    result: GoalResult = required_gpa(
        prev_gpa=3.5,
        prev_credits=30.0,
        this_credits=0.0,
        target=4.0,
    )

    assert result.status == "오류"
    assert result.is_achievable is False
    assert result.required_gpa is None
    assert format_gpa(result.required_gpa) == "-"
    assert "0" in result.message


def test_required_gpa_negative_inputs_error() -> None:
    """오류 케이스: 학점 또는 평점이 음수인 경우."""
    result: GoalResult = required_gpa(
        prev_gpa=-1.0,
        prev_credits=30.0,
        this_credits=18.0,
        target=4.0,
    )

    assert result.status == "오류"
    assert result.is_achievable is False
    assert result.required_gpa is None


def test_required_gpa_target_exceeds_max_gpa() -> None:
    """오류 케이스: 목표 평점이 만점을 초과하는 경우."""
    result: GoalResult = required_gpa(
        prev_gpa=3.5,
        prev_credits=30.0,
        this_credits=18.0,
        target=5.0,
        max_gpa=4.5,
    )

    assert result.status in ("오류", "달성 불가")
    assert result.is_achievable is False


def test_format_gpa() -> None:
    """화면 표시용 평점 서식 변환 테스트."""
    assert format_gpa(4.3333333333) == "4.33"
    assert format_gpa(4.0) == "4.00"
    assert format_gpa(None) == "-"
