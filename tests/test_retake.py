"""재수강 추천 테스트. 기대값은 손으로 계산했다.

현재: A(3, C0)=6, B(3, A+)=13.5, C(2, F)=0, D(4, C+)=10 → 29.5 / 12학점
A0로 재수강하면: A +6, C +8, D +6 (분모 12는 그대로)
"""
from itertools import combinations

import pytest

from calc import Course
from core.retake import compare_retake, minimum_retake_plan, retake_candidates


@pytest.fixture
def records() -> dict[str, list[Course]]:
    """학기별 성적 예시."""
    return {"2025-1": [Course("A", 3, "C0"), Course("B", 3, "A+")],
            "2025-2": [Course("C", 2, "F"), Course("D", 4, "C+")]}


def test_C플러스_이하만_상승폭_순으로_추천한다(records: dict) -> None:
    """C(+8/12)가 1위, A와 D(+6/12)는 학점이 적은 A가 먼저. A+인 B는 제외."""
    result = retake_candidates(records)
    assert [c.name for c in result] == ["C", "A", "D"]
    assert result[0].gain == pytest.approx(8 / 12)
    assert result[0].new_cumulative == pytest.approx(37.5 / 12)
    assert result[0].new_grade == "A0"


def test_P과목과_올라가지_않는_성적은_제외한다() -> None:
    """P는 대상이 아니고, 재수강 예상 성적이 현재 이하면 추천하지 않는다."""
    data = {"2025-1": [Course("P과목", 2, "P"), Course("C0과목", 3, "C0")]}
    assert [c.name for c in retake_candidates(data)] == ["C0과목"]
    assert retake_candidates(data, "C0") == []


def test_선택한_과목의_재수강_전후_평점(records: dict) -> None:
    """C와 D를 재수강하면 (29.5+8+6)/12."""
    before, after = compare_retake(records, [("2025-2", "C"), ("2025-2", "D")])
    assert before == pytest.approx(29.5 / 12)
    assert after == pytest.approx(43.5 / 12)


@pytest.mark.parametrize("target, names, after", [
    (3.0, ["C"], 37.5 / 12),
    (3.5, ["C", "A"], 43.5 / 12),
    (4.0, ["C", "A", "D"], 49.5 / 12),
])
def test_목표에_필요한_최소_과목(records: dict, target: float, names: list, after: float) -> None:
    """상승폭이 큰 과목부터 목표를 넘을 때까지 고른다."""
    plan = minimum_retake_plan(records, target)
    assert plan.status == "가능"
    assert [c.name for c in plan.courses] == names
    assert plan.after == pytest.approx(after)


def test_더_적은_과목으로는_목표에_못_미친다(records: dict) -> None:
    """최소 개수 검증: 1과목 조합은 어느 것도 3.5를 넘지 못한다."""
    keys = [(c.semester, c.name) for c in retake_candidates(records)]
    assert all(compare_retake(records, list(k))[1] < 3.5 for k in combinations(keys, 1))


def test_이미_달성과_불가를_구분한다(records: dict) -> None:
    """현재보다 낮은 목표는 이미 달성, 전부 재수강해도 모자라면 불가."""
    done = minimum_retake_plan(records, 2.0)
    assert (done.status, done.courses) == ("이미 달성", [])
    over = minimum_retake_plan(records, 4.2)
    assert over.status == "달성 불가"
    assert over.after == pytest.approx(49.5 / 12)


def test_재수강_성적은_A0를_넘을_수_없다(records: dict) -> None:
    """학교 기준 재수강 최대 성적은 A0다."""
    assert retake_candidates(records, "A+") == []
    assert minimum_retake_plan(records, 3.0, "A+").status == "오류"


def test_기록이_없으면_오류다() -> None:
    """계산할 성적이 없으면 예외 대신 안내를 돌려준다."""
    assert minimum_retake_plan({}, 3.0).status == "오류"
