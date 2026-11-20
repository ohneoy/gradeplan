"""목표 학점 역산 및 성적 시뮬레이션 화면."""

import streamlit as st
import pandas as pd
from core.grade import Course, GRADE_POINTS
from core.goal import (
    DEFAULT_MAX_GPA,
    STATUS_ACHIEVABLE,
    STATUS_ALREADY_ACHIEVED,
    STATUS_ERROR,
    STATUS_UNACHIEVABLE,
    required_gpa,
)
from core.simulation import compare_scenarios, simulate_semester


def render_goal_view() -> None:
    """목표 학점 역산 및 시뮬레이션 UI 뷰를 렌더링한다."""
    st.subheader("🎯 목표 학점 역산 및 시뮬레이션")

    tab_calc, tab_sim = st.tabs(["🎯 목표 학점 역산기", "🧪 성적 시뮬레이션 및 시나리오 비교"])

    with tab_calc:
        st.markdown("##### 📌 목표 누적 학점을 위한 이번 학기 필요 평점 역산")
        st.caption("기존 이수한 성적과 이번 학기 이수 예정 학점을 바탕으로 목표 평점 달성에 필요한 평점을 계산합니다.")

        c1, c2 = st.columns(2)
        with c1:
            prev_gpa = st.number_input(
                "기존 누적 평점",
                min_value=0.0,
                max_value=4.5,
                value=3.80,
                step=0.01,
                key="goal_prev_gpa",
            )
            prev_credits = st.number_input(
                "기존 취득 학점",
                min_value=0.0,
                max_value=200.0,
                value=30.0,
                step=1.0,
                key="goal_prev_credits",
            )
        with c2:
            this_credits = st.number_input(
                "이번 학기 수강 학점",
                min_value=0.0,
                max_value=30.0,
                value=18.0,
                step=1.0,
                key="goal_this_credits",
            )
            target_gpa = st.number_input(
                "목표 누적 평점",
                min_value=0.0,
                max_value=4.5,
                value=4.00,
                step=0.01,
                key="goal_target_gpa",
            )

        if this_credits <= 0:
            st.error("이번 학기 수강 학점은 0보다 커야 합니다.")
        else:
            result = required_gpa(
                prev_gpa=float(prev_gpa),
                prev_credits=float(prev_credits),
                this_credits=float(this_credits),
                target=float(target_gpa),
            )

            if result.status == STATUS_ACHIEVABLE:
                req_val = result.required_gpa if result.required_gpa is not None else 0.0
                st.success(
                    f"✨ **달성 가능**: 이번 학기에 최소 **{req_val:.2f}점** 이상의 평점을 취득해야 목표 평점({target_gpa:.2f})을 달성할 수 있습니다."
                )
            elif result.status == STATUS_UNACHIEVABLE:
                req_val = result.required_gpa if result.required_gpa is not None else 0.0
                st.warning(
                    f"⚠️ **달성 불가**: 목표 평점을 달성하기 위해 필요한 평점이 **{req_val:.2f}점**으로 4.50 만점을 초과합니다."
                )
            elif result.status == STATUS_ALREADY_ACHIEVED:
                st.info(
                    f"🏆 **이미 달성**: 이번 학기에 추가 평점을 받지 않아도 이미 목표 평점({target_gpa:.2f})을 충족했거나 달성 가능한 상태입니다."
                )
            elif result.status == STATUS_ERROR:
                st.error(result.message)

    with tab_sim:
        st.markdown("##### 🧪 과목별 예상 등급 변경 및 시나리오 분석")
        courses: list[Course] = st.session_state.get("courses", [])

        if not courses:
            st.info("성적 관리 탭에서 과목을 먼저 등록해 주세요.")
            return

        st.markdown("###### 과목별 예상 성적(Override) 설정")
        overrides: dict[str, str] = {}
        cols = st.columns(min(3, len(courses)))
        available_grades = ["A+", "A0", "B+", "B0", "C+", "C0", "D+", "D0", "F", "P"]

        for i, course in enumerate(courses):
            with cols[i % len(cols)]:
                selected_grade = st.selectbox(
                    f"{course.name} ({course.credits}학점)",
                    options=available_grades,
                    index=available_grades.index(course.grade)
                    if course.grade in available_grades
                    else 0,
                    key=f"sim_override_{course.name}_{i}",
                )
                overrides[course.name] = selected_grade

        sim_result = simulate_semester(
            courses=courses,
            grade_overrides=overrides,
            prev_gpa=float(prev_gpa),
            prev_credits=float(prev_credits),
        )
        st.metric(
            label="시뮬레이션 적용 학기 평점",
            value=f"{sim_result.semester_gpa:.2f} / 4.50",
        )

        st.markdown("---")
        st.markdown("###### 📊 시나리오별 비교 분석")
        scenarios = {
            "최선 시나리오 (All A+)": {c.name: "A+" for c in courses},
            "현실 시나리오 (선택한 성적)": overrides,
            "보통 시나리오 (All B0)": {c.name: "B0" for c in courses},
            "최악 시나리오 (All C0)": {c.name: "C0" for c in courses},
        }

        comparison = compare_scenarios(
            courses=courses,
            scenarios=scenarios,
            prev_gpa=float(prev_gpa),
            prev_credits=float(prev_credits),
            target=float(target_gpa),
        )

        comp_data = []
        for name, data in comparison.scenarios.items():
            comp_data.append(
                {
                    "시나리오": name,
                    "학기 예상 평점": f"{data.semester_gpa:.2f}",
                    "예상 누적 평점": f"{data.cumulative_gpa:.2f}",
                    "목표 학점": f"{data.target_gpa:.2f}",
                    "목표 대비 차이": f"{data.gpa_diff:+.2f}",
                    "달성 여부": "✅ 달성" if data.is_achieved else "❌ 미달",
                }
            )

        st.dataframe(pd.DataFrame(comp_data), use_container_width=True, hide_index=True)
