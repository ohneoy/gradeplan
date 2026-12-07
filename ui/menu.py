"""상단 메뉴 바와, 마우스를 올리면 펼쳐지는 메가 메뉴."""
import streamlit as st

# (상단 메뉴 이름, 펼침 소제목, [(항목 이름, 페이지 키)])
MENU = [
    ("홈", "GradePlan", [("홈", "home"), ("학점계산기 요약", "summary")]),
    ("성적 기록", "성적을 기록하고",
     [("과목 추가", "add"), ("학기별 과목 보기", "list"), ("수정 · 삭제", "edit"),
      ("시간표 등록", "timetable")]),
    ("학점 확인", "내 학점을 확인하며",
     [("학기 평점", "sem_gpa"), ("누적 평점", "cum_gpa"), ("이수 학점", "credits"),
      ("학기별 평점 그래프", "chart")]),
    ("목표 설정", "목표를 세우고",
     [("목표 학점 역산", "goal"), ("성적 시뮬레이션", "sim"), ("필요 평점 확인", "need")]),
    ("학점 전략", "전략을 짜 보고",
     [("성적 조합 찾기", "combo"), ("재수강 추천", "retake")]),
]


TOPBAR_MENU = MENU[1:]  # 홈 묶음은 상단 바에서 빼고, 펼침 메뉴와 로고로 접근한다


def _active_index(pages: dict, current_title: str) -> int | None:
    """현재 페이지가 속한 상단 메뉴 묶음의 번호를 찾는다(홈 묶음은 상단 바에 없어 None)."""
    for i, (_, _, items) in enumerate(TOPBAR_MENU):
        if any(pages[key].title == current_title for _, key in items):
            return i
    return None


def render_topbar(pages: dict, current_title: str) -> None:
    """상단 바의 메뉴 링크를 그리고 현재 묶음을 진하게 표시한다."""
    active = _active_index(pages, current_title)
    with st.container(key="topbar"):
        cols = st.columns(len(TOPBAR_MENU))
        for col, (name, _, items) in zip(cols, TOPBAR_MENU):
            with col:
                st.page_link(pages[items[0][1]], label=name)
    if active is not None:
        st.markdown(f"<style>.st-key-topbar [data-testid='stColumn']:nth-child({active + 1}) a, "
                    f".st-key-topbar [data-testid='stColumn']:nth-child({active + 1}) a * "
                    "{color: #191F28 !important; font-weight: 700 !important;}</style>", unsafe_allow_html=True)


def render_mega_menu(pages: dict) -> None:
    """페이지 딕셔너리({키: st.Page})로 펼침 메뉴를 그린다."""
    with st.container(key="mega"):
        cols = st.columns(len(MENU))
        for col, (_, caption, items) in zip(cols, MENU):
            with col:
                st.markdown(f'<div class="gp-mega-cap">{caption}</div>', unsafe_allow_html=True)
                for label, key in items:
                    st.page_link(pages[key], label=label)
