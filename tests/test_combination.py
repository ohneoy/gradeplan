"""성적 조합 탐색 테스트. 기대값은 손으로 계산했다."""
from itertools import product

import pytest

from calc import GRADE_POINTS
from core.combination import PlannedCourse, find_grade_combinations


def _two_courses(low: str, high: str) -> list[PlannedCourse]:
    """3학점 과목 두 개를 같은 성적 범위로 만든다."""
    return [PlannedCourse("가", 3, low, high), PlannedCourse("나", 3, low, high)]


def test_목표를_넘는_조합_수와_현실적인_순서() -> None:
    """B0~A+ 두 과목, 목표 4.0: 평점 합 8.0 이상인 6가지(전체 16가지)."""
    result = find_grade_combinations(_two_courses("B0", "A+"), 4.0)
    assert (result.status, result.achievable_count, result.total_count) == ("가능", 6, 16)
    assert result.combinations[0].grades == ("A0", "A0")  # 합 8.0이면서 가장 고르게
    assert {c.grades for c in result.combinations[1:3]} == {("A+", "B+"), ("B+", "A+")}
    assert result.combinations[0].semester_gpa == pytest.approx(4.0)
    assert len(result.combinations) == 5


def test_범위로는_달성할_수_없으면_불가() -> None:
    """최고 성적이 B+면 평균 4.0은 불가능하다."""
    result = find_grade_combinations(_two_courses("B0", "B+"), 4.0)
    assert (result.status, result.achievable_count, result.combinations) == ("달성 불가", 0, [])


def test_최저_성적만으로도_달성하면_모든_조합이_해당() -> None:
    """목표 3.0은 B0 두 개로도 충족되므로 16가지 전부다."""
    result = find_grade_combinations(_two_courses("B0", "A+"), 3.0)
    assert result.achievable_count == 16
    assert result.combinations[0].grades == ("B0", "B0")


def test_여섯_과목_전체_범위의_경우의_수를_다룬다() -> None:
    """9등급 6과목은 9**6 = 531,441가지다."""
    courses = [PlannedCourse(f"과목{i}", 3, "F", "A+") for i in range(6)]
    result = find_grade_combinations(courses, 0.0)
    assert result.total_count == result.achievable_count == 531_441


def test_학점이_다른_과목은_전수조사와_일치한다() -> None:
    """가지치기 결과가 모든 경우를 직접 세어 본 것과 같아야 한다."""
    credits = [4, 1, 3, 2]
    courses = [PlannedCourse(f"과목{i}", c, "C0", "A+") for i, c in enumerate(credits)]
    grades = ["C0", "C+", "B0", "B+", "A0", "A+"]
    totals = [sum(GRADE_POINTS[g] * c for g, c in zip(combo, credits))
              for combo in product(grades, repeat=len(credits))]
    reached = [t for t in totals if t / sum(credits) >= 3.7]
    result = find_grade_combinations(courses, 3.7)
    assert result.achievable_count == len(reached)
    assert result.combinations[0].semester_gpa == pytest.approx(min(reached) / sum(credits))


@pytest.mark.parametrize("courses, target", [
    ([], 4.0),
    ([PlannedCourse("가", 3, "A+", "B0")], 4.0),   # 최저가 최고보다 높음
    ([PlannedCourse("가", 5, "B0", "A+")], 4.0),   # 학점 범위 밖
    ([PlannedCourse("", 3, "B0", "A+")], 4.0),     # 빈 과목명
    ([PlannedCourse("가", 3, "B0", "A+")] * 2, 4.0),  # 중복 과목명
    ([PlannedCourse("가", 3, "B0", "A+")], 4.6),   # 만점 초과 목표
])
def test_잘못된_입력은_오류_메시지를_준다(courses: list[PlannedCourse], target: float) -> None:
    """예외 대신 오류 상태와 안내 문구를 돌려준다."""
    result = find_grade_combinations(courses, target)
    assert result.status == "오류"
    assert result.message
