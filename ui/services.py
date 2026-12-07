"""UI가 사용하는 core 연결 지점.

계산은 담당자 모듈을 그대로 호출하고, 이 파일은 화면에서 쓰기 편한 모양으로만 바꿔 준다.
- 학기·누적 평점: calc.py (최우석)
- 목표 역산: core/goal.py (최정열)
- 시뮬레이션: core/simulation.py (최정열)
- 성적 조합 탐색: core/combination.py, 재수강 추천: core/retake.py (웹 화면 담당)
"""
from calc import GRADE_POINTS as GRADES, MAX_GPA, Course, calculate_semester_gpa
from core.combination import MAX_COURSES, PlannedCourse, find_grade_combinations
from core.cumulative import cumulative_gpa_of as cumulative_gpa
from core.goal import (
    STATUS_ACHIEVABLE,
    STATUS_ALREADY_ACHIEVED,
    STATUS_ERROR,
    STATUS_UNACHIEVABLE,
    format_gpa,
    required_gpa,
)
from core.retake import (
    RETAKE_MAX_GRADE,
    allowed_retake_grades,
    compare_retake,
    minimum_retake_plan,
    retake_candidates,
)
from core.simulation import simulate_semester as _simulate_semester


def semester_gpa(courses: list[Course]) -> float | None:
    """한 학기 과목들의 평점을 돌려준다(계산할 수 없으면 None)."""
    gpa, _credits, _message = calculate_semester_gpa(courses)
    return gpa


def simulate_semester(courses: list[Course], grade_overrides: dict[str, str]) -> float:
    """예상 등급을 바꿨을 때의 학기 평점을 돌려준다."""
    return _simulate_semester(courses, grade_overrides).semester_gpa


try:  # 그래프 담당(charts.py) 모듈이 합쳐지면 자동으로 연결된다.
    from charts import semester_gpa_figure  # (학기, 평점) 목록 -> matplotlib Figure
except ImportError:
    semester_gpa_figure = None