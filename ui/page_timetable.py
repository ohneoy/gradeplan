"""시간표 등록 화면: 수강 중이라 아직 성적이 없는 과목을 저장한다."""
from html import escape

import pandas as pd
import streamlit as st

from ui import state
from ui.style import course_block, empty_state, metric_card, page_header

_PENDING_LABEL = "수강 중"


def _add_form() -> None:
    """시간표 과목 등록 폼을 그린다."""
    with st.form("add_planned", clear_on_submit=True):
        st.markdown('<div class="gp-form-title"><span></span>수강 과목 담기</div>'
                    '<div class="gp-form-sub">이번 학기에 듣고 있는 과목을 입력해 주세요</div>', unsafe_allow_html=True)
        c1, c2 = st.columns([2, 1])
        name = c1.text_input("과목명", placeholder="예) 심화프로그래밍")
        credits = c2.select_slider("이수 학점", options=[1, 2, 3, 4], value=3)
        if st.form_submit_button("시간표에 담기", type="primary", width="stretch"):
            if error := state.add_planned(name, credits):
                st.error(error)
            else:
                st.success("시간표에 담았습니다.")


def _editor() -> None:
    """표에서 시간표를 수정·삭제한다."""
    current = st.session_state.timetable
    edited = st.data_editor(
        pd.DataFrame(current), key=f"timetable_{len(current)}", num_rows="dynamic",
        hide_index=True, width="stretch",
        column_config={
            "name": st.column_config.TextColumn("과목명", required=True),
            "credits": st.column_config.NumberColumn("이수 학점", min_value=1, max_value=4, step=1, required=True),
        })
    rows = edited.to_dict("records")
    if rows == current:
        return
    if error := state.replace_planned(rows):
        st.error(error)
    else:
        st.rerun()


def render() -> None:
    """시간표 등록 페이지를 그린다."""
    page_header("시간표 등록", "아직 성적이 나오지 않은 과목을 저장해 두면 성적 조합 찾기와 목표 계산에서 불러옵니다.")
    _add_form()
    courses = state.planned_courses()
    if not courses:
        empty_state("아직 담은 과목이 없어요.")
        return
    st.markdown(metric_card("이번 학기 수강 학점", str(sum(c.credits for c in courses)),
                            f"{len(courses)}과목", "학점", tone=0), unsafe_allow_html=True)
    blocks = "".join(course_block(i, escape(c.name), c.credits, _PENDING_LABEL) for i, c in enumerate(courses))
    st.markdown(f'<div class="gp-grid" style="margin-top:14px">{blocks}</div>', unsafe_allow_html=True)
    with st.expander("수정 · 삭제"):
        _editor()
        st.caption("행을 선택하고 Delete 키(또는 휴지통 아이콘)로 삭제할 수 있습니다.")
