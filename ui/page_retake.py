"""재수강 추천 화면: 추천 순위, 선택 비교, 목표 달성 최소 조합."""
from html import escape

import streamlit as st

from ui import state
from ui.config import DEFAULT_TARGET_GPA, GPA_STEP
from ui.services import (
    MAX_GPA,
    RETAKE_MAX_GRADE,
    STATUS_ALREADY_ACHIEVED,
    STATUS_ERROR,
    STATUS_UNACHIEVABLE,
    allowed_retake_grades,
    compare_retake,
    cumulative_gpa,
    format_gpa,
    minimum_retake_plan,
    retake_candidates,
)
from ui.style import empty_state, grade_chip, metric_card, page_header


def _section(title: str) -> None:
    """소제목을 표시한다."""
    st.markdown(f'<div class="gp-sem"><span class="name">{title}</span></div>', unsafe_allow_html=True)


def _candidate_table(candidates: list) -> str:
    """재수강 후보 표 HTML을 만든다."""
    rows = "".join(
        f"<tr><td><b>{rank}</b></td><td>{c.semester}</td><td>{escape(c.name)}</td>"
        f'<td class="num">{c.credits}</td><td>{grade_chip(c.grade)} → {grade_chip(c.new_grade)}</td>'
        f'<td class="num">{format_gpa(c.new_cumulative)}</td><td class="num"><b>+{format_gpa(c.gain)}</b></td></tr>'
        for rank, c in enumerate(candidates, start=1))
    return ('<div style="overflow-x:auto"><table class="gp-table"><tr><th>순위</th><th>학기</th><th>과목</th>'
            '<th class="num">학점</th><th>성적</th><th class="num">재수강 후 누적</th>'
            f'<th class="num">상승</th></tr>{rows}</table></div>')


def _compare_section(records: dict, candidates: list, new_grade: str) -> None:
    """여러 과목을 골라 재수강 전후 평점을 비교한다."""
    _section("선택 비교")
    labels = {f"{c.semester} · {c.name} ({c.grade})": (c.semester, c.name) for c in candidates}
    picked = st.multiselect("재수강할 과목을 골라 보세요", list(labels), placeholder="과목 선택")
    before, after = compare_retake(records, [labels[p] for p in picked], new_grade)
    c1, c2 = st.columns(2)
    c1.markdown(metric_card("재수강 전 누적 평점", format_gpa(before), "현재", tone=1), unsafe_allow_html=True)
    change = f"+{format_gpa(after - before)} 상승" if picked else "과목을 고르면 계산돼요"
    c2.markdown(metric_card("재수강 후 누적 평점", format_gpa(after), change, tone=0), unsafe_allow_html=True)


def _plan_section(records: dict, new_grade: str) -> None:
    """목표 누적 평점에 필요한 최소 재수강 과목을 보여 준다."""
    _section("목표를 위한 최소 재수강")
    target = st.number_input("목표 누적 평점", 0.0, MAX_GPA, DEFAULT_TARGET_GPA, step=GPA_STEP, key="retake_target")
    plan = minimum_retake_plan(records, target, new_grade)
    if plan.status == STATUS_ERROR:
        st.error(plan.message)
        return
    if plan.status == STATUS_ALREADY_ACHIEVED:
        st.success(plan.message)
        return
    summary = f"{plan.message} (누적 {format_gpa(plan.before)} → {format_gpa(plan.after)})"
    st.warning(summary) if plan.status == STATUS_UNACHIEVABLE else st.success(summary)
    if plan.courses:
        st.markdown(_candidate_table(plan.courses), unsafe_allow_html=True)


def render() -> None:
    """재수강 추천 페이지를 그린다."""
    page_header("재수강 추천", f"C+ 이하 과목 중 다시 들으면 누적 평점이 많이 오르는 순서로 보여 줍니다. "
                              f"재수강 최고 성적은 {RETAKE_MAX_GRADE}입니다.")
    records = state.records_by_semester()
    if not records:
        empty_state("먼저 '과목 추가'에서 과목을 등록해 주세요.")
        return
    new_grade = st.selectbox("재수강에서 받을 것으로 예상하는 성적", allowed_retake_grades())
    st.markdown(metric_card("현재 누적 평점", format_gpa(cumulative_gpa(list(records.values()))),
                            f"{MAX_GPA} 만점", tone=0), unsafe_allow_html=True)
    candidates = retake_candidates(records, new_grade)
    if not candidates:
        empty_state("재수강 대상(C+ 이하) 과목이 없어요.")
        return
    _section("추천 순위")
    st.markdown(_candidate_table(candidates), unsafe_allow_html=True)
    _compare_section(records, candidates, new_grade)
    _plan_section(records, new_grade)
