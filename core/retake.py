"""재수강 추천: 어떤 과목을 다시 들으면 누적 평점이 많이 오르는지 계산한다.

가정: 재수강 성적이 기존 성적을 대체한다. 재수강으로 받을 수 있는 최고 성적은 A0다.
"""
from dataclasses import dataclass, field, replace
from typing import Final

from calc import GRADE_POINTS, Course
from core.cumulative import cumulative_gpa_of
from core.goal import STATUS_ACHIEVABLE, STATUS_ALREADY_ACHIEVED, STATUS_ERROR, STATUS_UNACHIEVABLE

RETAKE_MAX_GRADE: Final[str] = "A0"
RETAKE_ELIGIBLE_LIMIT: Final[str] = "C+"  # 이 성적 이하만 추천 대상
TOLERANCE: Final[float] = 1e-9

CourseKey = tuple[str, str]  # (학기, 과목명)
Records = dict[str, list[Course]]


@dataclass
class RetakeCandidate:
    """재수강 후보 과목 하나."""

    semester: str
    name: str
    credits: int
    grade: str
    new_grade: str
    new_cumulative: float
    gain: float


@dataclass
class RetakePlan:
    """목표 달성에 필요한 최소 재수강 계획."""

    status: str
    message: str
    before: float | None = None
    after: float | None = None
    courses: list[RetakeCandidate] = field(default_factory=list)


def allowed_retake_grades() -> list[str]:
    """재수강 예상 성적으로 고를 수 있는 등급(A0 이하, 높은 순)."""
    limit = GRADE_POINTS[RETAKE_MAX_GRADE]
    return [g for g, p in GRADE_POINTS.items() if GRADE_POINTS[RETAKE_ELIGIBLE_LIMIT] < p <= limit]


def _cumulative(records: Records) -> float | None:
    """학기 순서대로 누적 평점을 계산한다."""
    return cumulative_gpa_of([records[s] for s in sorted(records)])


def _can_improve(course: Course, new_grade: str) -> bool:
    """추천 대상 성적이고, 재수강 성적이 지금보다 높은지 확인한다."""
    point = GRADE_POINTS.get(course.grade)
    return point is not None and point <= GRADE_POINTS[RETAKE_ELIGIBLE_LIMIT] < GRADE_POINTS[new_grade]


def _apply(records: Records, keys: set[CourseKey], new_grade: str) -> Records:
    """선택한 과목의 성적을 재수강 성적으로 바꾼 새 기록을 만든다."""
    return {sem: [replace(c, grade=new_grade) if (sem, c.name) in keys and _can_improve(c, new_grade) else c
                  for c in courses]
            for sem, courses in records.items()}


def retake_candidates(records: Records, new_grade: str = RETAKE_MAX_GRADE) -> list[RetakeCandidate]:
    """C+ 이하 과목을 누적 평점 상승폭이 큰 순서로 돌려준다."""
    before = _cumulative(records)
    if before is None or new_grade not in allowed_retake_grades():
        return []
    result = []
    for sem, courses in records.items():
        for course in (c for c in courses if _can_improve(c, new_grade)):
            after = _cumulative(_apply(records, {(sem, course.name)}, new_grade))
            result.append(RetakeCandidate(sem, course.name, course.credits, course.grade,
                                          new_grade, after, after - before))
    # 상승폭이 같으면 학점이 적은 과목을 먼저 (부담이 작다)
    return sorted(result, key=lambda c: (-round(c.gain, 9), c.credits, c.semester, c.name))


def compare_retake(records: Records, selected: list[CourseKey],
                   new_grade: str = RETAKE_MAX_GRADE) -> tuple[float | None, float | None]:
    """선택한 과목들을 재수강하기 전과 후의 누적 평점을 돌려준다."""
    before = _cumulative(records)
    if before is None or new_grade not in allowed_retake_grades():
        return before, None
    return before, _cumulative(_apply(records, set(selected), new_grade))


def _pick_until(records: Records, candidates: list[RetakeCandidate], target: float,
                new_grade: str) -> tuple[list[RetakeCandidate], float]:
    """상승폭이 큰 과목부터 목표를 넘을 때까지 고른다.

    학점(분모)이 변하지 않아 과목별 상승폭은 그대로 더해지므로, 이 순서가 최소 과목 수를 보장한다.
    """
    chosen: list[RetakeCandidate] = []
    after = _cumulative(records)
    for candidate in candidates:
        chosen.append(candidate)
        after = _cumulative(_apply(records, {(c.semester, c.name) for c in chosen}, new_grade))
        if after >= target - TOLERANCE:
            break
    return chosen, after


def minimum_retake_plan(records: Records, target: float,
                        new_grade: str = RETAKE_MAX_GRADE) -> RetakePlan:
    """목표 누적 평점에 필요한 최소 재수강 과목 조합을 찾는다."""
    before = _cumulative(records)
    if before is None:
        return RetakePlan(STATUS_ERROR, "계산할 성적 기록이 없습니다.")
    if new_grade not in allowed_retake_grades():
        return RetakePlan(STATUS_ERROR, f"재수강 성적은 {RETAKE_MAX_GRADE} 이하만 선택할 수 있습니다.", before)
    if before >= target - TOLERANCE:
        return RetakePlan(STATUS_ALREADY_ACHIEVED, "재수강 없이 이미 목표를 달성했습니다.", before, before)
    chosen, after = _pick_until(records, retake_candidates(records, new_grade), target, new_grade)
    if after < target - TOLERANCE:
        message = "대상 과목을 모두 재수강해도 목표에 도달할 수 없습니다."
        return RetakePlan(STATUS_UNACHIEVABLE, message, before, after, chosen)
    return RetakePlan(STATUS_ACHIEVABLE, f"{len(chosen)}과목을 재수강하면 목표를 달성합니다.", before, after, chosen)
