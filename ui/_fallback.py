"""임시 구현: core/가 준비되기 전 화면 확인용. 병합 후 삭제한다."""
from dataclasses import dataclass

MAX_GPA = 4.5
GRADES = {"A+": 4.5, "A0": 4.0, "B+": 3.5, "B0": 3.0, "C+": 2.5,
          "C0": 2.0, "D+": 1.5, "D0": 1.0, "F": 0.0}
POSSIBLE, IMPOSSIBLE, ALREADY = "가능", "불가", "이미 달성"


@dataclass
class Course:
    """과목 데이터."""
    name: str
    credits: int
    grade: str


@dataclass
class GoalResult:
    """목표 역산 결과."""
    required: float | None
    status: str
    message: str


def _sums(courses: list[Course]) -> tuple[float, int]:
    """가중 점수 합과 학점 합을 구한다."""
    return (sum(GRADES[c.grade] * c.credits for c in courses),
            sum(c.credits for c in courses))


def semester_gpa(courses: list[Course]) -> float | None:
    """학기 평점을 계산한다."""
    pts, cr = _sums(courses)
    return pts / cr if cr else None


def cumulative_gpa(courses: list[Course]) -> float | None:
    """누적 평점을 계산한다."""
    return semester_gpa(courses)


def required_gpa(prev_gpa: float, prev_credits: int, this_credits: int,
                 target: float, max_gpa: float = MAX_GPA) -> GoalResult:
    """목표 달성에 필요한 이번 학기 평점을 계산한다."""
    if this_credits <= 0:
        return GoalResult(None, IMPOSSIBLE, "이번 학기 학점이 0이라 계산할 수 없습니다.")
    need = (target * (prev_credits + this_credits) - prev_gpa * prev_credits) / this_credits
    if need > max_gpa:
        return GoalResult(need, IMPOSSIBLE, "현재 조건에서 달성 어려움")
    if need <= 0:
        return GoalResult(need, ALREADY, "이미 달성 가능")
    return GoalResult(need, POSSIBLE, "목표 달성이 가능합니다.")


def simulate_semester(courses: list[Course], grade_overrides: dict[str, str]) -> float | None:
    """예상 등급을 바꾼 학기 평점을 계산한다."""
    return semester_gpa([Course(c.name, c.credits, grade_overrides.get(c.name, c.grade))
                         for c in courses])
