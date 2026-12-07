"""기능 1: 과목 추가 / 학기별 보기 / 수정·삭제 화면."""
import pandas as pd
import streamlit as st

from ui import state
from ui.services import GRADES, format_gpa, semester_gpa
from ui.config import YEAR_DEFAULT, YEAR_MAX, YEAR_MIN
from ui.style import course_block, empty_state, page_header, semester_title


def _add_form() -> None:
    """과목 등록 폼을 그린다."""
    with st.form("add_course", clear_on_submit=True):
        st.markdown('<div class="gp-form-title"><span></span>새 과목 등록</div>'
                    '<div class="gp-form-sub">수강한 과목을 입력해 주세요</div>', unsafe_allow_html=True)
        c1, c2, c3 = st.columns([2, 1, 3])
        year = c1.number_input("학년도", YEAR_MIN, YEAR_MAX, YEAR_DEFAULT, step=1)
        term = c2.selectbox("학기", [1, 2])
        name = c3.text_input("과목명", placeholder="예) 심화프로그래밍")
        c4, c5 = st.columns(2)
        credits = c4.select_slider("이수 학점", options=[1, 2, 3, 4], value=3)
        grade = c5.select_slider("성적", options=list(GRADES)[::-1], value="A+")
        if st.form_submit_button("과목 등록", type="primary", width="stretch"):
            err = state.add_course(f"{year}-{term}", name, credits, grade)
            if err:
                st.error(err) if "이미" not in err else st.warning(err)
            else:
                st.success("과목을 추가했습니다.")


def _semester_title(sem: str) -> str:
    """학기 제목 HTML을 만든다."""
    cs = state.courses_of(sem)
    return semester_title(sem, format_gpa(semester_gpa(cs)), sum(c.credits for c in cs))


def _semester_editor(semester: str) -> None:
    """학기별 과목 표를 수정 가능한 형태로 그린다."""
    df = pd.DataFrame(st.session_state.records[semester])
    edited = st.data_editor(
        df, key=f"edit_{semester}", num_rows="dynamic", hide_index=True, width="stretch",
        column_config={
            "name": st.column_config.TextColumn("과목명", required=True),
            "credits": st.column_config.NumberColumn("이수 학점", min_value=1, max_value=4, step=1, required=True),
            "grade": st.column_config.SelectboxColumn("성적", options=list(GRADES), required=True),
        })
    rows = edited.to_dict("records")
    if rows != st.session_state.records[semester]:
        err = state.replace_semester(semester, rows)
        if err:
            st.error(err)
        elif not rows:
            del st.session_state.records[semester]
            st.rerun()


def render_add() -> None:
    """과목 추가 페이지를 그린다."""
    page_header("과목 추가", "학년도·학기·과목명·이수 학점·성적을 입력해 과목을 등록합니다.")
    _add_form()
    n = len(state.all_courses())
    st.markdown(f'<div class="gp-desc" style="margin-top:14px">현재 {len(state.semesters())}개 학기, '
                f'{n}개 과목이 등록되어 있어요. 등록한 과목은 \'학기별 과목 보기\'에서 확인하세요.</div>',
                unsafe_allow_html=True)


def render_list() -> None:
    """학기별 과목 보기 페이지를 그린다."""
    page_header("학기별 과목 보기", "등록한 과목을 학기별 색 블록으로 한눈에 봅니다.")
    sems = state.semesters()
    if not sems:
        empty_state("아직 등록된 과목이 없습니다.<br>'과목 추가'에서 첫 과목을 등록해 보세요.")
        return
    for sem in sems:
        st.markdown(_semester_title(sem), unsafe_allow_html=True)
        blocks = "".join(course_block(i, c.name, c.credits, c.grade)
                         for i, c in enumerate(state.courses_of(sem)))
        st.markdown(f'<div class="gp-grid">{blocks}</div>', unsafe_allow_html=True)


def render_edit() -> None:
    """수정·삭제 페이지를 그린다."""
    page_header("수정 · 삭제", "표에서 과목을 직접 고치거나, 행을 선택해 삭제합니다.")
    sems = state.semesters()
    if not sems:
        empty_state("수정할 과목이 없습니다.<br>'과목 추가'에서 과목을 먼저 등록해 주세요.")
        return
    for sem in sems:
        st.markdown(_semester_title(sem), unsafe_allow_html=True)
        _semester_editor(sem)
    st.caption("행을 선택하고 Delete 키(또는 휴지통 아이콘)로 삭제할 수 있습니다.")
