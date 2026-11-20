"""기능 2: 학기 평점 / 누적 평점 / 이수 학점 화면."""
import altair as alt
import pandas as pd
import streamlit as st

from ui import state
from ui.config import GRADUATION_CREDITS
from ui.services import GRADES, MAX_GPA, cumulative_gpa, semester_gpa, semester_gpa_figure
from ui.style import empty_state, grade_chip, metric_card, page_header, semester_title


def _fmt(v: float | None) -> str:
    """평점을 소수 둘째 자리 문자열로 표시한다."""
    return "-" if v is None else f"{v:.2f}"


def _course_table(courses: list) -> str:
    """과목별 평점·가중 점수 표 HTML을 만든다."""
    rows = "".join(
        f'<tr><td>{c.name}</td><td class="num">{c.credits}</td><td>{grade_chip(c.grade)}</td>'
        f'<td class="num">{GRADES[c.grade]:.1f}</td><td class="num">{GRADES[c.grade] * c.credits:.1f}</td></tr>'
        for c in courses)
    pts = sum(GRADES[c.grade] * c.credits for c in courses)
    foot = (f'<tr class="sum"><td>합계</td><td class="num">{sum(c.credits for c in courses)}</td>'
            f'<td></td><td></td><td class="num">{pts:.1f}</td></tr>')
    return ('<table class="gp-table"><tr><th>과목</th><th class="num">이수 학점</th><th>성적</th>'
            f'<th class="num">평점</th><th class="num">가중 점수</th></tr>{rows}{foot}</table>')


def render_semester() -> None:
    """학기 평점 페이지를 그린다."""
    page_header("학기 평점", "학기마다 (평점 × 이수 학점)의 합을 이수 학점으로 나눈 값입니다.")
    sems = state.semesters()
    if not sems:
        empty_state("먼저 '과목 추가'에서 과목을 등록해 주세요.")
        return
    for i, sem in enumerate(sems):
        cs = state.courses_of(sem)
        c1, c2 = st.columns([1, 2])
        c1.markdown(metric_card(f"{sem} 학기 평점", _fmt(semester_gpa(cs)),
                                f"{sum(c.credits for c in cs)}학점", f"/ {MAX_GPA}",
                                ratio=(semester_gpa(cs) or 0) / MAX_GPA, tone=i), unsafe_allow_html=True)
        c2.markdown(_course_table(cs), unsafe_allow_html=True)
        st.write("")


def render_cumulative() -> None:
    """누적 평점 페이지를 그린다."""
    page_header("누적 평점", "학기 평균을 단순 평균하지 않고, 전체 과목을 학점으로 다시 가중 계산합니다.")
    sems = state.semesters()
    if not sems:
        empty_state("먼저 '과목 추가'에서 과목을 등록해 주세요.")
        return
    gpa = cumulative_gpa(state.course_groups())
    st.markdown(metric_card("현재 누적 평점", _fmt(gpa), f"{MAX_GPA} 만점 기준", f"/ {MAX_GPA}",
                            ratio=(gpa or 0) / MAX_GPA, tone=0), unsafe_allow_html=True)
    st.markdown('<div class="gp-sem"><span class="name">학기별 누적 변화</span></div>', unsafe_allow_html=True)
    rows = ""
    for i, sem in enumerate(sems):
        rows += (f'<tr><td>{sem}</td><td class="num">{_fmt(semester_gpa(state.courses_of(sem)))}</td>'
                 f'<td class="num"><b>{_fmt(cumulative_gpa(state.course_groups(sems[:i + 1])))}</b></td></tr>')
    st.markdown('<table class="gp-table"><tr><th>학기</th><th class="num">학기 평점</th>'
                f'<th class="num">누적 평점</th></tr>{rows}</table>', unsafe_allow_html=True)


def render_credits() -> None:
    """이수 학점 페이지를 그린다."""
    page_header("이수 학점", "학기별로 취득한 학점과 졸업 학점까지의 진행 상황입니다.")
    sems = state.semesters()
    if not sems:
        empty_state("먼저 '과목 추가'에서 과목을 등록해 주세요.")
        return
    total = sum(c.credits for c in state.all_courses())
    c1, c2, c3 = st.columns(3)
    c1.markdown(metric_card("취득 학점", str(total), "전체 학기 합계", "학점", tone=6), unsafe_allow_html=True)
    c2.markdown(metric_card("졸업 학점", str(GRADUATION_CREDITS), "기준(임시)", "학점", tone=7),
                unsafe_allow_html=True)
    c3.markdown(metric_card("남은 학점", str(max(GRADUATION_CREDITS - total, 0)), "졸업까지", "학점",
                            ratio=min(total / GRADUATION_CREDITS, 1), tone=8), unsafe_allow_html=True)
    st.markdown('<div class="gp-sem"><span class="name">학기별 이수 학점</span></div>', unsafe_allow_html=True)
    for i, sem in enumerate(sems):
        cr = sum(c.credits for c in state.courses_of(sem))
        st.markdown(f'<div class="gp-credit-row"><span class="s">{sem}</span><div class="bar">'
                    f'<div style="width:{min(cr / 24, 1) * 100:.0f}%"></div></div><span class="v">{cr}학점</span></div>',
                    unsafe_allow_html=True)


def _chart_rows(sems: list[str]) -> pd.DataFrame:
    """학기별 평점·누적 평점 데이터프레임을 만든다."""
    rows = []
    for i, sem in enumerate(sems):
        rows.append({"학기": sem, "학기 평점": semester_gpa(state.courses_of(sem)),
                     "누적 평점": cumulative_gpa(state.course_groups(sems[:i + 1]))})
    return pd.DataFrame(rows).set_index("학기")


def _preview_chart(data: pd.DataFrame) -> alt.Chart:
    """학기 평점·누적 평점 꺾은선(점 포함) 임시 미리보기를 만든다."""
    long = data.reset_index().melt("학기", var_name="구분", value_name="평점")
    return (alt.Chart(long).mark_line(point=alt.OverlayMarkDef(size=90), strokeWidth=3).encode(
        x=alt.X("학기:N", axis=alt.Axis(labelAngle=0, title=None)),
        y=alt.Y("평점:Q", scale=alt.Scale(domain=[0, MAX_GPA]), axis=alt.Axis(title=None)),
        color=alt.Color("구분:N", scale=alt.Scale(domain=["학기 평점", "누적 평점"],
                                                  range=["#E8372C", "#2B4C8C"]), legend=alt.Legend(title=None, orient="top")),
        tooltip=["학기", "구분", alt.Tooltip("평점:Q", format=".2f")]).properties(height=340))


def render_chart() -> None:
    """학기별 평점 그래프 페이지를 그린다."""
    page_header("학기별 평점 그래프", "학기가 지날수록 평점이 어떻게 변했는지 그래프로 봅니다.")
    sems = state.semesters()
    if not sems:
        empty_state("먼저 '과목 추가'에서 과목을 등록해 주세요.")
        return
    data = _chart_rows(sems)
    if semester_gpa_figure is not None:
        st.pyplot(semester_gpa_figure([(s, semester_gpa(state.courses_of(s))) for s in sems]))
        return
    st.markdown('<div class="gp-chart-note"><span class="gp-chip" style="background:#FFF6CC;color:#8A6D00">'
                '연결 예정</span> 그래프 기능이 합쳐지면 이 자리에 표시돼요. 지금은 임시 미리보기예요.</div>',
                unsafe_allow_html=True)
    with st.container(border=True):
        st.altair_chart(_preview_chart(data), width="stretch")
    if len(sems) < 2:
        st.caption("학기가 2개 이상 등록되면 평점이 변하는 선이 이어져 보여요.")
