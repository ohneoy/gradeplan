"""목표 평점을 넘는 성적 조합 탐색.

경우의 수가 많아(9등급 6과목 = 531,441가지) 하나씩 만들지 않고,
"몇 번째 과목부터, 몇 점이 더 필요한가"를 기준으로 결과를 재사용하며(메모이제이션)
남은 과목이 모두 최고 성적이어도 모자란 가지는 바로 버린다(가지치기).
"""
import heapq
import math
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Final

from calc import GRADE_POINTS, MAX_CREDIT, MAX_GPA, MIN_CREDIT
from core.goal import STATUS_ACHIEVABLE, STATUS_ERROR, STATUS_UNACHIEVABLE

TOP_COUNT: Final[int] = 5
MAX_COURSES: Final[int] = 10
UNITS_PER_POINT: Final[int] = 2  # 평점이 0.5 단위라 2를 곱해 정수로 계산한다
TOLERANCE: Final[float] = 1e-9


@dataclass
class PlannedCourse:
    """수강 예정 과목과 받을 수 있을 것 같은 성적 범위."""

    name: str
    credits: int
    min_grade: str
    max_grade: str


@dataclass
class GradeCombination:
    """과목 순서대로의 성적과 그때의 학기 평점."""

    grades: tuple[str, ...]
    semester_gpa: float


@dataclass
class CombinationResult:
    """조합 탐색 결과."""

    status: str
    message: str
    achievable_count: int = 0
    total_count: int = 0
    combinations: list[GradeCombination] = field(default_factory=list)


@dataclass(frozen=True)
class _Option:
    """한 과목이 받을 수 있는 성적 하나."""

    grade: str
    units: int  # 평점 × 학점 × 2
    step: int  # 범위의 최저 성적에서 몇 단계 위인지


def _validate_course(course: PlannedCourse) -> str | None:
    """과목 하나의 입력값을 검증한다."""
    if not course.name or not course.name.strip():
        return "과목명을 입력해 주세요."
    if course.credits not in range(MIN_CREDIT, MAX_CREDIT + 1):
        return f"'{course.name}'의 학점은 {MIN_CREDIT}~{MAX_CREDIT} 정수여야 합니다."
    if course.min_grade not in GRADE_POINTS or course.max_grade not in GRADE_POINTS:
        return f"'{course.name}'의 성적 범위를 선택해 주세요."
    if GRADE_POINTS[course.min_grade] > GRADE_POINTS[course.max_grade]:
        return f"'{course.name}'의 최저 성적이 최고 성적보다 높습니다."
    return None


def _validate(courses: list[PlannedCourse], target: float) -> str | None:
    """전체 입력값을 검증한다."""
    if not courses:
        return "과목을 하나 이상 입력해 주세요."
    if len(courses) > MAX_COURSES:
        return f"과목은 최대 {MAX_COURSES}개까지 계산할 수 있습니다."
    if not 0 <= target <= MAX_GPA:
        return f"목표 평점은 0~{MAX_GPA} 사이여야 합니다."
    for course in courses:
        if error := _validate_course(course):
            return error
    if len({c.name.strip() for c in courses}) != len(courses):
        return "같은 과목명이 두 번 입력되었습니다."
    return None


def _options(course: PlannedCourse) -> tuple[_Option, ...]:
    """성적 범위 안의 선택지를 낮은 성적부터 만든다."""
    low, high = GRADE_POINTS[course.min_grade], GRADE_POINTS[course.max_grade]
    grades = sorted((g for g, p in GRADE_POINTS.items() if low <= p <= high), key=GRADE_POINTS.get)
    return tuple(_Option(g, round(GRADE_POINTS[g] * UNITS_PER_POINT) * course.credits, i)
                 for i, g in enumerate(grades))


def _max_rest(options: list[tuple[_Option, ...]]) -> list[int]:
    """i번째 과목부터 모두 최고 성적일 때의 점수 목록."""
    return [sum(o[-1].units for o in options[i:]) for i in range(len(options) + 1)]


def _count_reaching(options: list[tuple[_Option, ...]], needed: int) -> int:
    """필요 점수 이상이 되는 조합의 수를 센다."""
    max_rest = _max_rest(options)

    @lru_cache(maxsize=None)
    def count(index: int, need: int) -> int:
        """index번째 과목부터 need점 이상을 만드는 경우의 수."""
        if need > max_rest[index]:
            return 0  # 가지치기: 남은 과목이 모두 최고 성적이어도 불가능
        if index == len(options):
            return 1
        return sum(count(index + 1, max(need - o.units, 0)) for o in options[index])

    return count(0, needed)


def _best_reaching(options: list[tuple[_Option, ...]], needed: int) -> tuple:
    """(총점, 상승 단계 제곱합, 성적들)이 작은 순서로 상위 조합을 고른다."""
    max_rest = _max_rest(options)

    @lru_cache(maxsize=None)
    def best(index: int, need: int) -> tuple:
        """index번째 과목부터 need점 이상을 만드는 상위 목록."""
        if need > max_rest[index]:
            return ()
        if index == len(options):
            return ((0, 0, ()),)
        found = ((units + o.units, spread + o.step ** 2, (o.grade, *grades))
                 for o in options[index]
                 for units, spread, grades in best(index + 1, max(need - o.units, 0)))
        return tuple(heapq.nsmallest(TOP_COUNT, found))

    return best(0, needed)


def find_grade_combinations(courses: list[PlannedCourse], target: float) -> CombinationResult:
    """목표 학기 평점 이상이 되는 성적 조합의 수와 현실적인 상위 조합을 찾는다."""
    if error := _validate(courses, target):
        return CombinationResult(STATUS_ERROR, error)
    options = [_options(c) for c in courses]
    credits = sum(c.credits for c in courses)
    needed = max(math.ceil(target * credits * UNITS_PER_POINT - TOLERANCE), 0)
    total = math.prod(len(o) for o in options)
    achievable = _count_reaching(options, needed)
    if not achievable:
        message = "선택한 성적 범위로는 목표를 달성할 수 없습니다."
        return CombinationResult(STATUS_UNACHIEVABLE, message, 0, total)
    combos = [GradeCombination(grades, units / UNITS_PER_POINT / credits)
              for units, _spread, grades in _best_reaching(options, needed)]
    message = f"전체 {total:,}가지 중 {achievable:,}가지가 목표 이상입니다."
    return CombinationResult(STATUS_ACHIEVABLE, message, achievable, total, combos)
