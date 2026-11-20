"""성적 통계 및 차트 시각화 화면."""

import streamlit as st
from core.grade import Course, calculate_semester_gpa
from charts import create_gpa_trend_chart, create_grade_distribution_chart
from db import load_all_courses


def render_chart_view() -> None:
    """성적 통계 및 차트 UI 뷰를 렌더링한다."""
    st.subheader("📊 성적 통계 및 추이 분석")

    all_data = load_all_courses()
    current_courses: list[Course] = st.session_state.get("courses", [])

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("##### 📈 학기별 평점 추이")
        semesters: list[str] = []
        gpas: list[float] = []

        if all_data:
            for sem, courses in all_data.items():
                sem_gpa, gpa_credits, _ = calculate_semester_gpa(courses)
                if gpa_credits > 0:
                    semesters.append(sem)
                    gpas.append(sem_gpa)

        # DB 데이터가 없을 경우 세션의 현재 과목도 함께 포함
        if not semesters and current_courses:
            sem_gpa, gpa_credits, _ = calculate_semester_gpa(current_courses)
            current_sem = st.session_state.get("current_semester", "현재 학기")
            if gpa_credits > 0:
                semesters = [current_sem]
                gpas = [sem_gpa]

        if semesters and gpas:
            target_gpa = st.session_state.get("goal_target_gpa", 4.0)
            fig_trend = create_gpa_trend_chart(semesters, gpas, float(target_gpa))
            st.pyplot(fig_trend)
        else:
            st.info("차트를 그릴 학기 성적 데이터가 부족합니다.")

    with col2:
        st.markdown("##### 🍩 등급별 분포")
        if current_courses:
            fig_dist = create_grade_distribution_chart(current_courses)
            st.pyplot(fig_dist)
        else:
            st.info("등록된 과목이 없습니다.")
