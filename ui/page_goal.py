"""기능 3: 목표 학점 역산 / 성적 시뮬레이션 / 필요 평점 확인 화면."""
import streamlit as st

from ui import state
from ui.services import (
    GRADES,
    MAX_GPA,
    STATUS_ACHIEVABLE,
    STATUS_ALREADY_ACHIEVED,
    STATUS_ERROR,
    STATUS_UNACHIEVABLE,
    cumulative_gpa,
    format_gpa,
    required_gpa,
    simulate_semester,
)
from ui.config import DEFAULT_TARGET_GPA, GPA_STEP, MAX_PREV_CREDITS, MAX_THIS_CREDITS
from ui.style import empty_state, metric_card, need_row, page_header, status_card

_KIND = {STATUS_ACHIEVABLE: (0, "목표 달성 가능"), STATUS_ALREADY_ACHIEVED: (2, "이미 달성"),
         STATUS_UNACHIEVABLE: (3, "달성 어려움"), STATUS_ERROR: (3, "입력 확인")}
_TARGETS = [3.5, 3.8, 4.0, 4.2, 4.5]
_TIMETABLE = "시간표 (수강 중)"


_SAMPLE = (3.80, 30, 18)  # 등록된 성적이 없을 때 보여 줄 예시값 (기존 평점, 기존 학점, 이번 학기 학점)


def _registered_defaults(sem: str | None) -> tuple[float, int, int]:
    """등록된 성적으로 (기존 평점, 기존 학점, 이번 학기 학점) 기본값을 만든다."""
    sems = state.semesters()
    if sem == _TIMETABLE:
        earlier, this = sems, state.planned_courses()
    elif sem in sems:
        earlier, this = sems[:sems.index(sem)], state.courses_of(sem)
    else:
        return _SAMPLE
    prev = [c for s in earlier for c in state.courses_of(s)]
    return (cumulative_gpa(state.course_groups(earlier)) or 0.0, sum(c.credits for c in prev),
            sum(c.credits for c in this))


def _sync_defaults(sem: str | None, defaults: tuple) -> None:
    """등록 데이터나 선택 학기가 바뀌면 입력칸 값을 새 기본값으로 갱신한다."""
    sig = (sem, defaults)
    keys = ("g_prev", "g_prev_cr", "g_this_cr")
    if st.session_state.get("goal_sig") != sig or any(k not in st.session_state for k in keys):
        st.session_state.update(goal_sig=sig, g_prev=defaults[0], g_prev_cr=defaults[1], g_this_cr=defaults[2])


def _select_semester() -> str | None:
    """'이번 학기'로 볼 대상을 고른다. 시간표가 있으면 기본값이다."""
    sems = state.semesters()
    options = ([_TIMETABLE] if state.planned_courses() else []) + sems
    if not options:
        return None
    default = 0 if options[0] == _TIMETABLE else len(options) - 1
    return st.selectbox("이번 학기로 볼 대상", options, index=default, key="goal_sem")


def _source_note(sem: str | None, prev_credits: int) -> str:
    """입력칸을 무엇으로 채웠는지 설명하는 문구를 만든다."""
    if sem is None:
        return "등록된 성적이 없어 예시 값을 넣었어요. 과목을 등록하면 내 성적으로 채워져요."
    basis = ("시간표를 이번 학기로, 성적 기록 전체를 기존 성적으로" if sem == _TIMETABLE
             else f"{sem} 학기를 이번 학기로, 그 이전 학기를 기존 성적으로")
    note = f"{basis} 채웠어요. 숫자는 직접 바꿀 수 있어요."
    return note if prev_credits else note + " (기존 성적이 없어 0으로 뒀어요.)"


def _inputs(with_target: bool) -> tuple:
    """등록한 성적으로 채운 입력칸을 보여 주고, 사용자가 바꾼 값을 돌려준다."""
    sem = _select_semester()
    defaults = _registered_defaults(sem)
    _sync_defaults(sem, defaults)
    st.caption(_source_note(sem, defaults[1]))
    with st.container(border=True):
        cols = st.columns(4 if with_target else 3)
        prev_gpa = cols[0].number_input("기존 누적 평점", 0.0, MAX_GPA, step=GPA_STEP, key="g_prev")
        prev_cr = cols[1].number_input("기존 학점", 0, max(MAX_PREV_CREDITS, defaults[1]), key="g_prev_cr")
        this_cr = cols[2].number_input("이번 학기 학점", 0, max(MAX_THIS_CREDITS, defaults[2]), key="g_this_cr")
        target = cols[3].number_input("목표 누적 평점", 0.0, MAX_GPA, DEFAULT_TARGET_GPA, step=GPA_STEP,
                                      key="g_target") if with_target else None
    return prev_gpa, prev_cr, this_cr, target


def render_goal() -> None:
    """목표 학점 역산 페이지를 그린다."""
    page_header("목표 학점 역산", "목표 누적 평점에 도달하려면 이번 학기에 필요한 평균 평점을 계산합니다.")
    prev_gpa, prev_cr, this_cr, target = _inputs(True)
    res = required_gpa(prev_gpa, prev_cr, this_cr, target, MAX_GPA)
    kind, title = _KIND.get(res.status, (3, res.status))
    shown = format_gpa(res.required_gpa)
    left, right = st.columns([3, 2])
    left.markdown(status_card(kind, title, shown, res.message), unsafe_allow_html=True)
    ratio = _gauge_ratio(res.required_gpa)
    right.markdown(metric_card("필요 평점 / 만점", shown, "만점 대비 비율", f"/ {MAX_GPA}",
                               ratio=ratio, tone=5), unsafe_allow_html=True)


def render_simulation() -> None:
    """성적 시뮬레이션 페이지를 그린다."""
    page_header("성적 시뮬레이션", "과목별 예상 등급을 바꿔 학기 평점이 어떻게 달라지는지 비교합니다.")
    sems = state.semesters()
    if not sems:
        empty_state("'과목 추가'에서 과목을 등록하면 예상 등급을 바꿔 비교할 수 있습니다.")
        return
    sem = st.selectbox("학기 선택", sems, index=len(sems) - 1)
    courses = state.courses_of(sem)
    overrides = {}
    with st.container(border=True):
        cols = st.columns(min(len(courses), 3))
        for i, c in enumerate(courses):
            grades = list(GRADES)
            overrides[c.name] = cols[i % len(cols)].selectbox(
                f"{c.name} · {c.credits}학점", grades, index=grades.index(c.grade), key=f"sim_{sem}_{c.name}")
    before, after = simulate_semester(courses, {}), simulate_semester(courses, overrides)
    delta = after - before
    arrow = "▲" if delta > 0 else ("▼" if delta < 0 else "−")
    m1, m2 = st.columns(2)
    m1.markdown(metric_card("현재 학기 평점", format_gpa(before), "등록된 성적 기준",
                            ratio=before / MAX_GPA, tone=0), unsafe_allow_html=True)
    m2.markdown(metric_card("예상 학기 평점", format_gpa(after), f"{arrow} {format_gpa(abs(delta))} 변화",
                            ratio=after / MAX_GPA, tone=3), unsafe_allow_html=True)


def _gauge_ratio(required: float | None) -> float:
    """필요 평점이 만점에서 차지하는 비율(게이지 표시용)을 돌려준다."""
    return 0.0 if required is None else max(required, 0.0) / MAX_GPA


def _grade_hint(need: float | None) -> str:
    """필요 평점을 등급 범위 문장으로 풀어 쓴다."""
    if need is None:
        return "계산할 수 없어요"
    if need <= 0:
        return "이미 달성했어요"
    if need > MAX_GPA:
        return f"만점({MAX_GPA})을 넘어 어려워요"
    lower = [g for g, v in GRADES.items() if v <= need]
    upper = [g for g, v in GRADES.items() if v >= need]
    low = max(lower, key=GRADES.get) if lower else None
    up = min(upper, key=GRADES.get)
    if low is None:
        return f"평균 {up} 이하면 충분해요"
    return f"평균 {up} 수준이 필요해요" if low == up else f"평균 {low} ~ {up} 사이가 필요해요"


def render_required() -> None:
    """목표 평점별 필요 평점 카드 페이지를 그린다."""
    page_header("필요 평점 확인", "여러 목표 평점에 대해 이번 학기에 필요한 평균 평점을 한 번에 비교합니다.")
    prev_gpa, prev_cr, this_cr, _ = _inputs(False)
    st.write("")
    st.markdown('<div class="gp-need-head"><span>목표</span><span>만점 대비 필요 수준</span>'
                '<span>필요 평점</span><span style="justify-self:end">판정</span></div>', unsafe_allow_html=True)
    tones = {STATUS_ACHIEVABLE: 0, STATUS_ALREADY_ACHIEVED: 2, STATUS_UNACHIEVABLE: 3}
    rows = ""
    for target in _TARGETS:
        res = required_gpa(prev_gpa, prev_cr, this_cr, target, MAX_GPA)
        need = format_gpa(res.required_gpa)
        ratio = _gauge_ratio(res.required_gpa)
        rows += need_row(format_gpa(target), need, ratio, _grade_hint(res.required_gpa),
                         _KIND.get(res.status, (3, res.status))[1], tones.get(res.status, 3))
    st.markdown(rows, unsafe_allow_html=True)
