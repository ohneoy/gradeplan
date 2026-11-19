"""GradePlan - 대학생 성적 관리 및 목표 학점 시뮬레이션 웹 앱 메인 엔트리포인트."""

import streamlit as st
from ui.chart_view import render_chart_view
from ui.goal_view import render_goal_view
from ui.grade_view import render_grade_view


def main() -> None:
    """Streamlit 웹 애플리케이션을 초기화하고 실행한다."""
    st.set_page_config(
        page_title="GradePlan - 대학생 성적 관리 및 목표 학점 시뮬레이션",
        page_icon="🎓",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.title("🎓 GradePlan")
    st.caption("대학생 성적 관리 및 목표 학점 역산·시뮬레이션 서비스")

    with st.sidebar:
        st.header("⚙️ 메뉴 선택")
        menu = st.radio(
            "이동할 메뉴를 선택하세요",
            options=["성적 관리 및 계산", "목표 학점 역산 및 시뮬레이션", "성적 통계 및 차트"],
            index=0,
        )
        st.markdown("---")
        st.markdown(
            """
            **단축 정보**
            - 기본 만점: 4.50
            - 등급표: A+(4.5) ~ F(0.0), P/F
            - 목표 역산 공식 적용 완료
            """
        )

    if menu == "성적 관리 및 계산":
        render_grade_view()
    elif menu == "목표 학점 역산 및 시뮬레이션":
        render_goal_view()
    elif menu == "성적 통계 및 차트":
        render_chart_view()


if __name__ == "__main__":
    main()
