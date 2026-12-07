"""학기별 과목 묶음의 누적 평점 계산 (계산 자체는 calc.py를 사용한다)."""
from calc import Course, calculate_cumulative_gpa, calculate_semester_gpa


def cumulative_gpa_of(groups: list[list[Course]]) -> float | None:
    """학기 묶음을 차례로 합산한 누적 평점을 돌려준다(계산할 수 없으면 None)."""
    total: tuple[float, int] | None = None
    for courses in groups:
        gpa, credits, _message = calculate_semester_gpa(courses)
        if gpa is None:
            continue
        if total is None:
            total = (gpa, credits)
            continue
        cumulative, total_credits, _message = calculate_cumulative_gpa(total[0], total[1], gpa, credits)
        if cumulative is None:
            return None
        total = (cumulative, total_credits)
    return None if total is None else total[0]
