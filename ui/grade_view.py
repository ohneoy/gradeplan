"""과목별 성적 관리 및 학기/누적 학점 계산 화면."""

import streamlit as st
import pandas as pd
from core.grade import (
    Course,
    GRADE_POINTS,
    PASS_FAIL_GRADES,
    calculate_semester_gpa,
    calculate_cumulative_gpa,
)
from db import save_semester_courses, load_semester_courses


def render_grade_view() -> None:
    """성적 관리 및 학점 계산 UI 뷰를 렌더링한다."""
    st.subheader("📝 과목별 성적 관리 및 평점 계산")

    # 세션 상태 초기화
    if "courses" not in st.session_state:
        st.session_state.courses = [
            Course(name="컴퓨터구조", credits=3.0, grade="A+"),
            Course(name="알고리즘", credits=3.0, grade="A0"),
            Course(name="데이터베이스", credits=3.0, grade="B+"),
        ]
    if "current_semester" not in st.session_state:
        st.session_state.current_semester = "2026-1학기"

    # 학기 선택 및 데이터베이스 관리 영역
    col_sem, col_load, col_save = st.columns([2, 1, 1])
    with col_sem:
        semester = st.text_input(
            "학기명",
            value=st.session_state.current_semester,
            key="input_semester_name",
        )
        st.session_state.current_semester = semester
    with col_load:
        st.write("")
        st.write("")
        if st.button("DB에서 불러오기", use_container_width=True):
            loaded = load_semester_courses(st.session_state.current_semester)
            if loaded:
                st.session_state.courses = loaded
                st.success(f"{st.session_state.current_semester} 데이터를 불러왔습니다.")
            else:
                st.info("해당 학기에 저장된 데이터가 없습니다.")
    with col_save:
        st.write("")
        st.write("")
        if st.button("DB에 저장", use_container_width=True):
            save_semester_courses(
                st.session_state.current_semester, st.session_state.courses
            )
            st.success(f"{st.session_state.current_semester} 데이터가 저장되었습니다.")

    st.markdown("---")

    # 과목 추가 입력 폼
    st.markdown("##### 과목 추가")
    all_grades = list(GRADE_POINTS.keys()) + list(PASS_FAIL_GRADES)
    # 중복 제거 및 정렬된 등급 리스트
    selectable_grades = ["A+", "A0", "B+", "B0", "C+", "C0", "D+", "D0", "F", "P"]

    with st.form("add_course_form", clear_on_submit=True):
        fcol1, fcol2, fcol3, fcol4 = st.columns([3, 2, 2, 2])
        with fcol1:
            name = st.text_input("과목명", placeholder="예: 자료구조")
        with fcol2:
            credits = st.number_input("학점", min_value=0.5, max_value=10.0, value=3.0, step=0.5)
        with fcol3:
            grade = st.selectbox("성적", options=selectable_grades, index=0)
        with fcol4:
            st.write("")
            st.write("")
            submitted = st.form_submit_button("과목 추가", use_container_width=True)

        if submitted:
            if not name.strip():
                st.error("과목명을 입력해 주세요.")
            else:
                st.session_state.courses.append(
                    Course(name=name.strip(), credits=float(credits), grade=grade)
                )
                st.rerun()

    # 등록된 과목 목록 표시
    if st.session_state.courses:
        table_data = [
            {
                "번호": idx + 1,
                "과목명": c.name,
                "학점": f"{c.credits:.1f}",
                "등급": c.grade,
                "평점": f"{GRADE_POINTS[c.grade]:.1f}" if c.grade in GRADE_POINTS else "P/F",
            }
            for idx, c in enumerate(st.session_state.courses)
        ]
        st.dataframe(pd.DataFrame(table_data), use_container_width=True, hide_index=True)

        del_col1, del_col2 = st.columns([3, 1])
        with del_col1:
            del_idx = st.selectbox(
                "삭제할 과목 선택",
                options=range(len(st.session_state.courses)),
                format_func=lambda i: f"{i+1}. {st.session_state.courses[i].name} ({st.session_state.courses[i].credits}학점, {st.session_state.courses[i].grade})",
            )
        with del_col2:
            st.write("")
            st.write("")
            if st.button("선택 과목 삭제", use_container_width=True):
                st.session_state.courses.pop(del_idx)
                st.rerun()
    else:
        st.info("등록된 과목이 없습니다. 과목을 추가해 주세요.")

    st.markdown("---")

    # 실시간 평점 계산 결과 영역
    st.markdown("##### 📊 학기 및 누적 평점 계산")
    sem_gpa, gpa_credits, total_credits = calculate_semester_gpa(st.session_state.courses)

    mcol1, mcol2, mcol3 = st.columns(3)
    with mcol1:
        st.metric(
            label="이번 학기 신청 학점",
            value=f"{total_credits:.1f} 학점",
        )
    with mcol2:
        st.metric(
            label="평점 반영 학점",
            value=f"{gpa_credits:.1f} 학점",
        )
    with mcol3:
        st.metric(
            label="이번 학기 평점 (GPA)",
            value=f"{sem_gpa:.2f} / 4.50",
        )

    # 기존 누적 성적과 합산
    st.markdown("###### 기존 성적과 합산하여 누적 평점 계산")
    pcol1, pcol2 = st.columns(2)
    with pcol1:
        prev_gpa = st.number_input("기존 누적 평점", min_value=0.0, max_value=4.5, value=3.80, step=0.01)
    with pcol2:
        prev_credits = st.number_input("기존 취득 학점", min_value=0.0, max_value=200.0, value=30.0, step=1.0)

    cum_gpa = calculate_cumulative_gpa(
        prev_gpa=float(prev_gpa),
        prev_credits=float(prev_credits),
        this_gpa=sem_gpa,
        this_credits=gpa_credits,
    )
    cum_total_credits = float(prev_credits) + total_credits

    st.success(
        f"🎉 **최종 누적 평점: {cum_gpa:.2f} / 4.50** (총 취득 학점: {cum_total_credits:.1f}학점)"
    )
