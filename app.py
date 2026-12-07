"""GradePlan 진입점: 페이지 설정과 상단 내비게이션."""
from pathlib import Path

import streamlit as st

from ui import page_combo, page_courses, page_goal, page_gpa, page_home, page_retake, page_timetable, state
from ui.menu import render_mega_menu, render_topbar
from ui.style import apply_style, footer

LOGO_PATH = str(Path(__file__).parent / "ui" / "logo.svg")
ICON_PATH = Path(__file__).parent / "ui" / "assets" / "logo_icon.png"
# (키, 제목, 주소, 그리는 함수)
PAGE_DEFS = [
    ("home", "홈", "home", page_home.render_home),
    ("summary", "학점계산기 요약", "summary", page_home.render_summary),
    ("add", "과목 추가", "add", page_courses.render_add),
    ("list", "학기별 과목 보기", "list", page_courses.render_list),
    ("edit", "수정 · 삭제", "edit", page_courses.render_edit),
    ("timetable", "시간표 등록", "timetable", page_timetable.render),
    ("sem_gpa", "학기 평점", "semester-gpa", page_gpa.render_semester),
    ("cum_gpa", "누적 평점", "cumulative-gpa", page_gpa.render_cumulative),
    ("credits", "이수 학점", "credits", page_gpa.render_credits),
    ("chart", "학기별 평점 그래프", "chart", page_gpa.render_chart),
    ("goal", "목표 학점 역산", "goal", page_goal.render_goal),
    ("sim", "성적 시뮬레이션", "simulation", page_goal.render_simulation),
    ("need", "필요 평점 확인", "required", page_goal.render_required),
    ("combo", "성적 조합 찾기", "combinations", page_combo.render),
    ("retake", "재수강 추천", "retake", page_retake.render),
]


def main() -> None:
    """앱을 구성하고 선택된 페이지를 실행한다."""
    st.set_page_config(page_title="GradePlan", page_icon=str(ICON_PATH), layout="wide")
    apply_style()
    state.init_state()
    st.logo(LOGO_PATH, size="large")
    pages = {k: st.Page(fn, title=t, url_path=u, default=(k == "home")) for k, t, u, fn in PAGE_DEFS}
    nav = st.navigation(list(pages.values()), position="top")
    render_topbar(pages, nav.title)
    render_mega_menu(pages)
    nav.run()
    footer()


if __name__ == "__main__":
    main()
