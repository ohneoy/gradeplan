"""성적 시뮬레이션 및 목표 역산 모듈 (core 연동)."""

from core.goal import (
    DEFAULT_MAX_GPA,
    STATUS_ACHIEVABLE,
    STATUS_ALREADY_ACHIEVED,
    STATUS_ERROR,
    STATUS_UNACHIEVABLE,
    GoalResult,
    required_gpa,
)
from core.simulation import (
    ScenarioComparisonResult,
    ScenarioResult,
    SemesterSimulationResult,
    compare_scenarios,
    simulate_semester,
)

__all__ = [
    "DEFAULT_MAX_GPA",
    "STATUS_ACHIEVABLE",
    "STATUS_ALREADY_ACHIEVED",
    "STATUS_ERROR",
    "STATUS_UNACHIEVABLE",
    "GoalResult",
    "required_gpa",
    "SemesterSimulationResult",
    "ScenarioResult",
    "ScenarioComparisonResult",
    "simulate_semester",
    "compare_scenarios",
]
