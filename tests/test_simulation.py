"""성적 시뮬레이션 및 시나리오 비교 기능 단위 테스트."""

import pytest

from core.grade import Course
from core.simulation import (
    ScenarioComparisonResult,
    SemesterSimulationResult,
    compare_scenarios,
    simulate_semester,
)


@pytest.fixture
def sample_courses() -> list[Course]:
    """기획서 예시 기반 테스트 과목 목록을 제공한다."""
    return [
        Course(name="프로그래밍", credits=3.0, grade="A+"),
        Course(name="미분적분학", credits=3.0, grade="A"),
        Course(name="대학영어 1", credits=3.0, grade="A+"),
    ]


def test_simulate_semester_baseline(sample_courses: list[Course]) -> None:
    """기획서 정상 케이스: 3과목(A+, A, A+) 평점 계산 확인."""
    # 손계산: (3*4.5 + 3*4.0 + 3*4.5) / 9 = 39.0 / 9 = 4.333333333333333...
    res: SemesterSimulationResult = simulate_semester(sample_courses)

    assert res.status == "가능"
    assert res.semester_gpa == pytest.approx(4.333333333333333)
    assert res.gpa_credits == 9.0
    assert res.total_credits == 9.0


def test_simulate_semester_with_overrides(sample_courses: list[Course]) -> None:
    """과목별 성적 변경(오버라이드) 시뮬레이션 확인."""
    # 손계산: 미분적분학을 A(4.0) -> B+(3.5)로 변경
    # (3*4.5 + 3*3.5 + 3*4.5) / 9 = (13.5 + 10.5 + 13.5) / 9 = 37.5 / 9 = 4.166666666666667
    overrides = {"미분적분학": "B+"}
    res: SemesterSimulationResult = simulate_semester(
        sample_courses, grade_overrides=overrides
    )

    assert res.status == "가능"
    assert res.semester_gpa == pytest.approx(4.166666666666667)
    assert res.gpa_credits == 9.0
    # 원본 리스트는 불변이어야 함
    assert sample_courses[1].grade == "A"


def test_simulate_semester_with_pass_fail() -> None:
    """P/F 과목 포함 시 평점 및 분모 학점에서 제외되는지 확인."""
    courses = [
        Course(name="프로그래밍", credits=3.0, grade="A+"),
        Course(name="사회봉사", credits=1.0, grade="P"),
        Course(name="미분적분학", credits=3.0, grade="B"),
    ]
    # 손계산: P 과목 제외, 평점 학점 = 3 + 3 = 6
    # 가중합 = 3*4.5 + 3*3.0 = 13.5 + 9.0 = 22.5
    # 학기 평점 = 22.5 / 6.0 = 3.75
    # 총 학점 = 3 + 1 + 3 = 7.0
    res: SemesterSimulationResult = simulate_semester(courses)

    assert res.status == "가능"
    assert res.semester_gpa == pytest.approx(3.75)
    assert res.gpa_credits == 6.0
    assert res.total_credits == 7.0


def test_simulate_semester_cumulative_integration(
    sample_courses: list[Course],
) -> None:
    """기존 성적과 합산한 새로운 누적 평점 계산 확인."""
    # 손계산:
    # 기존: 3.80 / 30학점 (총점 114.0)
    # 이번: 39.0 / 9학점
    # 총점 = 114.0 + 39.0 = 153.0, 총 학점 = 39.0
    # 누적 평점 = 153.0 / 39.0 = 3.923076923076923...
    res: SemesterSimulationResult = simulate_semester(
        sample_courses, prev_gpa=3.80, prev_credits=30.0
    )

    assert res.cumulative_gpa == pytest.approx(153.0 / 39.0)
    assert res.total_cumulative_credits == 39.0


def test_simulate_semester_only_pass_fail() -> None:
    """평점 반영 과목이 없는 경우(P/F 과목만 수강) 예외 없이 처리되는지 확인."""
    courses = [Course(name="사회봉사", credits=2.0, grade="P")]
    res: SemesterSimulationResult = simulate_semester(courses)

    assert res.semester_gpa == 0.0
    assert res.gpa_credits == 0.0
    assert res.total_credits == 2.0
    assert "평점 반영" in res.message


def test_compare_scenarios() -> None:
    """여러 성적 시나리오 비교 및 목표 달성 여부 판정 확인."""
    courses = [
        Course(name="프로그래밍", credits=3.0, grade="B"),
        Course(name="미분적분학", credits=3.0, grade="B"),
    ]
    # 기존: 3.50 / 30학점 (기존 총점 105.0)
    # 목표: 3.60
    # 총 학점: 36.0
    # 시나리오1 '최선': 프로그래밍 A+(4.5), 미분적분학 A+(4.5)
    # 이번 학기 = 4.5, 누적 = (105 + 27) / 36 = 132 / 36 = 3.6666666666666665 >= 3.60 -> 달성
    # 시나리오2 '보통': 프로그래밍 B+(3.5), 미분적분학 B(3.0)
    # 이번 학기 = 19.5 / 6 = 3.25, 누적 = (105 + 19.5) / 36 = 124.5 / 36 = 3.4583333333333335 < 3.60 -> 미달
    scenarios = {
        "최선": {"프로그래밍": "A+", "미분적분학": "A+"},
        "보통": {"프로그래밍": "B+", "미분적분학": "B"},
    }

    result: ScenarioComparisonResult = compare_scenarios(
        courses=courses,
        scenarios=scenarios,
        prev_gpa=3.50,
        prev_credits=30.0,
        target=3.60,
    )

    best = result.scenarios["최선"]
    assert best.is_achieved is True
    assert best.status == "가능"
    assert best.semester_gpa == pytest.approx(4.5)
    assert best.cumulative_gpa == pytest.approx(132.0 / 36.0)
    assert best.gpa_diff == pytest.approx((132.0 / 36.0) - 3.60)

    moderate = result.scenarios["보통"]
    assert moderate.is_achieved is False
    assert moderate.status == "달성 불가"
    assert moderate.semester_gpa == pytest.approx(3.25)
    assert moderate.cumulative_gpa == pytest.approx(124.5 / 36.0)
    assert moderate.gpa_diff == pytest.approx((124.5 / 36.0) - 3.60)
