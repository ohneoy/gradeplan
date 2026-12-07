"""성적 조합 찾기 화면: 목표 평점을 넘는 현실적인 성적 조합을 보여 준다."""
from html import escape

import pandas as pd
import streamlit as st

from ui import state
from ui.config import (
    COMBO_DEFAULT_CREDITS,
    COMBO_DEFAULT_HIGH,
    COMBO_DEFAULT_LOW,
    COMBO_SAMPLE_COURSES,
    DEFAULT_TARGET_GPA,
    GPA_STEP,
)
from ui.services import (
    GRADES,
    MAX_COURSES,
    MAX_GPA,
    STATUS_ERROR,
    STATUS_UNACHIEVABLE,
    PlannedCourse,
    find_grade_combinations,
    format_gpa,
)
from ui.style import grade_chip, metric_card, page_header


def _default_pairs() -> list[tuple[str, int]]:
    """시간표 과목(없으면 예시)의 (과목명, 학점) 목록을 만든다."""
    planned = state.planned_courses()[:MAX_COURSES]
    return [(c.name, c.credits) for c in planned] or [
        (f"과목 {i}", COMBO_DEFAULT_CREDITS) for i in range(1, COMBO_SAMPLE_COURSES + 1)]


def _course_editor(low: str, high: str) -> list[PlannedCourse]:
    """과목별 학점과 성적 범위를 입력받는다."""
    grades = list(GRADES)
    pairs = _default_pairs()
    rows = pd.DataFrame([{"과목명": n, "학점": c, "최저 성적": low, "최고 성적": high} for n, c in pairs])
    table = st.data_editor(
        rows, key=f"combo_{low}_{high}_{pairs}", num_rows="dynamic",
        hide_index=True, width="stretch",
        column_config={
            "과목명": st.column_config.TextColumn(required=True),
            "학점": st.column_config.NumberColumn(min_value=1, max_value=4, step=1, required=True),
            "최저 성적": st.column_config.SelectboxColumn("본인이 생각하는 최저 성적", options=grades, required=True),
            "최고 성적": st.column_config.SelectboxColumn("본인이 생각하는 최고 성적", options=grades, required=True),
        })
    return [PlannedCourse(str(r["과목명"] or "").strip(), 0 if pd.isna(r["학점"]) else int(r["학점"]),
                          r["최저 성적"], r["최고 성적"]) for r in table.to_dict("records")]


def _combo_table(courses: list[PlannedCourse], combos: list) -> str:
    """상위 조합 표 HTML을 만든다."""
    head = "".join(f"<th>{escape(c.name)} ({c.credits})</th>" for c in courses)
    rows = "".join(
        f"<tr><td><b>{rank}</b></td>" + "".join(f"<td>{grade_chip(g)}</td>" for g in combo.grades)
        + f'<td class="num"><b>{format_gpa(combo.semester_gpa)}</b></td></tr>'
        for rank, combo in enumerate(combos, start=1))
    return (f'<div style="overflow-x:auto"><table class="gp-table"><tr><th>순위</th>{head}'
            f'<th class="num">학기 평점</th></tr>{rows}</table></div>')


def _show_result(courses: list[PlannedCourse], target: float) -> None:
    """조합 수와 상위 조합을 표시한다."""
    result = find_grade_combinations(courses, target)
    if result.status == STATUS_ERROR:
        st.error(result.message)
        return
    c1, c2 = st.columns(2)
    c1.markdown(metric_card("달성 가능한 조합", f"{result.achievable_count:,}", "목표 평점 이상", "가지", tone=0),
                unsafe_allow_html=True)
    c2.markdown(metric_card("전체 조합", f"{result.total_count:,}", "선택한 성적 범위", "가지", tone=1),
                unsafe_allow_html=True)
    st.write("")
    if result.status == STATUS_UNACHIEVABLE:
        st.warning(result.message)
        return
    st.success(result.message)
    st.markdown(f'<div class="gp-sem"><span class="name">현실적인 조합 상위 {len(result.combinations)}개</span>'
                '</div>', unsafe_allow_html=True)
    st.markdown(_combo_table(courses, result.combinations), unsafe_allow_html=True)
    st.caption("현실적인 순서: 목표를 넘는 조합 중 총점이 낮은 것 → 같으면 특정 과목에 몰리지 않고 고른 것")


def render() -> None:
    """성적 조합 찾기 페이지를 그린다."""
    page_header("성적 조합 찾기", "목표 학기 평점을 넘으려면 과목마다 어떤 성적이 필요한지 조합으로 보여 줍니다.")
    grades = list(GRADES)
    c1, c2, c3 = st.columns(3)
    target = c1.number_input("목표 학기 평점", 0.0, MAX_GPA, DEFAULT_TARGET_GPA, step=GPA_STEP)
    low = c2.selectbox("본인이 생각하는 최저 성적", grades, index=grades.index(COMBO_DEFAULT_LOW))
    high = c3.selectbox("본인이 생각하는 최고 성적", grades, index=grades.index(COMBO_DEFAULT_HIGH))
    st.caption(f"과목별로 범위를 바꿀 수 있어요. 최대 {MAX_COURSES}과목. 위의 최저·최고 성적을 바꾸면 표가 초기화됩니다.")
    if state.planned_courses():
        st.caption("'시간표 등록'에 넣은 과목을 불러왔어요.")
    else:
        st.info("'성적 기록 → 시간표 등록'에 수강 중인 과목을 넣으면 자동으로 불러와요. 지금은 예시 과목이에요.")
    _show_result(_course_editor(low, high), target)
