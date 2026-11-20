"""홈과 학점계산기 요약 화면."""
import streamlit as st

from ui import state
from ui.config import GRADUATION_CREDITS
from ui.services import MAX_GPA, cumulative_gpa
from ui.style import empty_state, feature_card, hero, metric_card, page_header, summary_card

_FEATURES = [
    ("성적 기록", "과목·이수 학점·성적을 등록하고 학기별로 보고, 수정·삭제해요.", 0),
    ("학점 확인", "학기 평점, 누적 평점, 이수 학점을 학점 가중치로 자동 계산해요.", 1),
    ("목표 설정", "목표 평점에 필요한 성적을 역산하고, 예상 등급을 바꿔 비교해요.", 4),
]


def _gpa_text() -> str:
    """누적 평점을 표시용 문자열로 만든다."""
    gpa = cumulative_gpa(state.course_groups())
    return "-" if gpa is None else f"{gpa:.2f}"


def render_home() -> None:
    """홈 페이지를 그린다."""
    hero("대학생 성적 관리 · 학점 예측", "성적은 기록하고,<br>목표는 계획하세요.")
    st.markdown(summary_card(_gpa_text(), str(MAX_GPA), str(sum(c.credits for c in state.all_courses())),
                             str(GRADUATION_CREDITS)), unsafe_allow_html=True)
    for col, (title, desc, tone) in zip(st.columns(3), _FEATURES):
        col.markdown(feature_card(title, desc, tone), unsafe_allow_html=True)


def render_summary() -> None:
    """학점계산기 요약 페이지를 그린다."""
    page_header("학점계산기 요약", "지금까지 등록한 성적의 핵심 숫자를 한눈에 봅니다.")
    courses = state.all_courses()
    if not courses:
        empty_state("먼저 '과목 추가'에서 과목을 등록해 주세요.")
        return
    total = sum(c.credits for c in courses)
    st.markdown(summary_card(_gpa_text(), str(MAX_GPA), str(total), str(GRADUATION_CREDITS)),
                unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    c1.markdown(metric_card("등록 학기", str(len(state.semesters())), "학기", tone=0), unsafe_allow_html=True)
    c2.markdown(metric_card("등록 과목", str(len(courses)), "과목", tone=1), unsafe_allow_html=True)
    c3.markdown(metric_card("졸업까지 남은 학점", str(max(GRADUATION_CREDITS - total, 0)), "학점", tone=4),
                unsafe_allow_html=True)
