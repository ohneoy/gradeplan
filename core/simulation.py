"""성적 시뮬레이션 및 시나리오 비교 모듈."""

from dataclasses import dataclass, field
from typing import Final

from calc import (
    MAX_GPA as DEFAULT_MAX_GPA,
    PASS_FAIL_GRADES,
    Course,
    calculate_cumulative_gpa,
    calculate_semester_gpa,
)

STATUS_ACHIEVABLE: Final[str] = "가능"
STATUS_UNACHIEVABLE: Final[str] = "달성 불가"
STATUS_ERROR: Final[str] = "오류"


@dataclass
class SemesterSimulationResult:
    """학기 시뮬레이션 결과 데이터 클래스."""

    semester_gpa: float
    gpa_credits: float
    total_credits: float
    cumulative_gpa: float | None = None
    total_cumulative_credits: float | None = None
    updated_courses: list[Course] = field(default_factory=list)
    status: str = STATUS_ACHIEVABLE
    message: str = ""


@dataclass
class ScenarioResult:
    """단일 시나리오 분석 결과 데이터 클래스."""

    scenario_name: str
    semester_gpa: float
    cumulative_gpa: float
    target_gpa: float
    gpa_diff: float
    status: str
    is_achieved: bool
    message: str


@dataclass
class ScenarioComparisonResult:
    """시나리오 간 비교 결과 데이터 클래스."""

    scenarios: dict[str, ScenarioResult]
    target: float
    best_scenario: str | None = None
    worst_scenario: str | None = None


def _apply_grade_overrides(
    courses: list[Course],
    grade_overrides: dict[str, str] | None,
) -> list[Course]:
    """과목 목록에 등급 변경(오버라이드)을 적용한 새 리스트를 생성한다."""
    if not grade_overrides:
        return [Course(c.name, c.credits, c.grade) for c in courses]

    new_courses: list[Course] = []
    for c in courses:
        new_grade = grade_overrides.get(c.name, c.grade)
        new_courses.append(Course(c.name, c.credits, new_grade))
    return new_courses


def _no_gpa_result(
    courses: list[Course],
    total_credits: int,
    message: str,
    status: str = STATUS_ACHIEVABLE,
) -> SemesterSimulationResult:
    """평점을 계산할 수 없을 때 돌려줄 결과를 만든다."""
    return SemesterSimulationResult(
        semester_gpa=0.0,
        gpa_credits=0.0,
        total_credits=total_credits,
        updated_courses=courses,
        status=status,
        message=message,
    )


def simulate_semester(
    courses: list[Course],
    grade_overrides: dict[str, str] | None = None,
    prev_gpa: float | None = None,
    prev_credits: int | None = None,
    max_gpa: float = DEFAULT_MAX_GPA,
) -> SemesterSimulationResult:
    """과목별 성적을 변경하여 이번 학기 및 누적 평점을 시뮬레이션한다."""
    applied = _apply_grade_overrides(courses, grade_overrides)
    total_credits = sum(c.credits for c in applied)

    if all(c.grade in PASS_FAIL_GRADES for c in applied):
        msg = "평점 반영 과목이 없습니다 (모든 과목이 P/F이거나 학점 0)."
        return _no_gpa_result(applied, total_credits, msg)

    sem_gpa, gpa_credits, sem_msg = calculate_semester_gpa(applied)
    if sem_gpa is None:
        return _no_gpa_result(applied, total_credits, sem_msg, STATUS_ERROR)

    cum_gpa: float | None = None
    total_cum_credits: int | None = None
    if prev_gpa is not None and prev_credits is not None:
        cum_gpa, total_cum_credits, cum_msg = calculate_cumulative_gpa(
            prev_gpa, prev_credits, sem_gpa, gpa_credits
        )
        if cum_gpa is None:
            return _no_gpa_result(applied, total_credits, cum_msg, STATUS_ERROR)

    return SemesterSimulationResult(
        semester_gpa=sem_gpa,
        gpa_credits=gpa_credits,
        total_credits=total_credits,
        cumulative_gpa=cum_gpa,
        total_cumulative_credits=total_cum_credits,
        updated_courses=applied,
        status=STATUS_ACHIEVABLE,
        message=f"시뮬레이션 학기 평점: {sem_gpa:.2f}",
    )


def _evaluate_scenario_result(
    name: str,
    sem_res: SemesterSimulationResult,
    target: float,
) -> ScenarioResult:
    """시나리오별 시뮬레이션 결과를 목표 학점과 비교 평가한다."""
    cum_gpa = sem_res.cumulative_gpa if sem_res.cumulative_gpa is not None else 0.0
    diff = cum_gpa - target
    is_achieved = cum_gpa >= target
    status = STATUS_ACHIEVABLE if is_achieved else STATUS_UNACHIEVABLE

    if is_achieved:
        msg = f"목표 달성 성공 (+{diff:.2f})"
    else:
        msg = f"현재 조건에서 달성 어려움 ({diff:.2f})"

    return ScenarioResult(
        scenario_name=name,
        semester_gpa=sem_res.semester_gpa,
        cumulative_gpa=cum_gpa,
        target_gpa=target,
        gpa_diff=diff,
        status=status,
        is_achieved=is_achieved,
        message=msg,
    )


def compare_scenarios(
    courses: list[Course],
    scenarios: dict[str, dict[str, str]],
    prev_gpa: float,
    prev_credits: int,
    target: float,
    max_gpa: float = DEFAULT_MAX_GPA,
) -> ScenarioComparisonResult:
    """여러 예상 성적 시나리오를 비교하여 목표 달성 가능 여부를 분석한다."""
    results: dict[str, ScenarioResult] = {}

    for name, overrides in scenarios.items():
        sem_res = simulate_semester(
            courses=courses,
            grade_overrides=overrides,
            prev_gpa=prev_gpa,
            prev_credits=prev_credits,
            max_gpa=max_gpa,
        )
        results[name] = _evaluate_scenario_result(name, sem_res, target)

    best_name = max(results, key=lambda k: results[k].cumulative_gpa, default=None)
    worst_name = min(results, key=lambda k: results[k].cumulative_gpa, default=None)

    return ScenarioComparisonResult(
        scenarios=results,
        target=target,
        best_scenario=best_name,
        worst_scenario=worst_name,
    )
