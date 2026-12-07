"""앱 전체에 적용하는 CSS와 HTML 컴포넌트 (웹사이트형 파스텔 스타일)."""
import streamlit as st

# 파스텔 팔레트: (배경, 글자)
TONES = [("#E8F0FF", "#2457C5"),   # 0: 연한 파랑
         ("#F3F4F6", "#374151"),   # 1: 연한 회색
         ("#D6E4FF", "#1B46A3"),   # 2: 파랑
         ("#E6EAF2", "#51607F"),   # 3: 회청색 (주의·달성 어려움 표시용)
         ("#F8F9FB", "#1A1A1A"),   # 4: 거의 흰색 + 검은 글자
         ("#ECEFF4", "#4B5563"),   # 5: 회색
         # 6~8: 이수 학점 페이지에서 명시적으로 지정해 쓰는 톤
         ("#E8F0FF", "#2457C5"), ("#F3F4F6", "#374151"), ("#F8F9FB", "#3B6FE0")]
PASTEL_COUNT = 6  # 자동 순환에 쓰는 색 개수


def _tone_css() -> str:
    """톤별 CSS 클래스를 만든다."""
    return "".join(f".t{i}{{background:{bg};}} .t{i} .tx{{color:{fg};}}"
                   for i, (bg, fg) in enumerate(TONES))


_CSS = """
<style>
@import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.css');

html, body, .stApp, .stApp *:not([data-testid="stIconMaterial"]):not(.material-symbols-rounded):not(code):not(pre) {
  font-family: 'Pretendard', 'Apple SD Gothic Neo', sans-serif !important;}
.stApp {background: #FFFFFF; color: #1A1A1A;}
footer, #MainMenu {display: none;}
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="stExpandSidebarButton"] {display: none;}

/* 상단 바 (내비게이션은 숨기지 않는다) */
[data-testid="stHeader"] {background: #FFFFFF; border-bottom: 1px solid #E6ECF8;}
[data-testid="stHeader"] {height: 4.5rem;}
[data-testid="stTopNav"] {display: none;}
.st-key-topbar {position: fixed; top: 0; left: 50%; transform: translateX(-50%); width: 620px; max-width: 90vw;
  height: 4.5rem; z-index: 999995; display: flex; flex-direction: column; justify-content: center;}
.st-key-topbar [data-testid="stHorizontalBlock"] {flex-wrap: nowrap; gap: 0; width: 100%;}
.st-key-topbar [data-testid="stColumn"] {min-width: 0 !important; flex: 1 1 0 !important;}
.st-key-topbar [data-testid="stPageLink"] a {justify-content: center; background: transparent; padding: 8px 0;}
.st-key-topbar [data-testid="stPageLink"] a:hover {background: transparent;}
.st-key-topbar [data-testid="stPageLink"] a * {color: #B0B8C1; font-size: 1.05rem; font-weight: 500; transition: color .15s;}
.st-key-topbar [data-testid="stPageLink"] a:hover * {color: #4E5968;}
.block-container {padding-top: 6rem; padding-bottom: 3rem; max-width: 1040px;}

/* 홈 */
.gp-hero {padding: 28px 0 26px;}
.gp-hero .cap {color: #3B6FE0; font-weight: 700; font-size: 1rem; margin-bottom: 10px;}
.gp-hero h1 {font-size: 3.2rem; font-weight: 800; letter-spacing: -0.04em; line-height: 1.18; margin: 0; padding: 0;}
.gp-summary {border: 1px solid #DDE6FA; border-radius: 20px; padding: 22px 28px; margin-bottom: 18px;}
.gp-summary h3 {margin: 0 0 14px; font-size: 1.25rem; font-weight: 800;}
.gp-summary .row {display: flex; gap: 32px; flex-wrap: wrap; align-items: baseline;}
.gp-summary .k {font-size: 1.05rem; color: #333; margin-right: 8px;}
.gp-summary .n {font-size: 1.6rem; font-weight: 800; color: #3B6FE0; font-variant-numeric: tabular-nums;}
.gp-summary .m {color: #9A9A9A; font-size: 1rem; margin-left: 4px;}
.gp-feature {border-radius: 20px; padding: 26px 24px; min-height: 170px;}
.gp-feature .ti {font-size: 1.25rem; font-weight: 800; margin-bottom: 10px;}
.gp-feature .de {font-size: .95rem; line-height: 1.55; color: #444;}

/* 페이지 제목 */
.gp-section {font-size: 1.5rem; font-weight: 800; margin: 4px 0 4px; letter-spacing: -0.02em;}
.gp-desc {color: #9A9A9A; font-size: .93rem; margin-bottom: 18px;}

/* 카드 */
.gp-card {border-radius: 18px; padding: 20px 22px; height: 100%; background: #F4F7FF;}
.gp-label {font-size: .82rem; color: #555; font-weight: 600; margin-bottom: 8px;}
.gp-value {font-size: 2.1rem; font-weight: 800; line-height: 1.1; letter-spacing: -0.02em;
  font-variant-numeric: tabular-nums;}
.gp-value small {font-size: .95rem; color: #777; font-weight: 600; margin-left: 4px;}
.gp-sub {font-size: .82rem; color: #555; margin-top: 8px;}
.gp-bar {height: 6px; background: rgba(255,255,255,.75); border-radius: 99px; margin-top: 12px; overflow: hidden;}
.gp-bar > div {height: 100%; background: #3B6FE0; border-radius: 99px;}
.t6 .gp-bar > div, .t7 .gp-bar > div, .t8 .gp-bar > div {background: #3B6FE0;}
.gp-status {border-radius: 18px; padding: 20px 24px;}
.gp-status .t {font-size: .85rem; font-weight: 700;}
.gp-status .v {font-size: 2.4rem; font-weight: 800; letter-spacing: -0.02em; line-height: 1.2;}
.gp-status .m {font-size: .92rem; margin-top: 2px; font-weight: 500;}

/* 학기·과목 블록 */
.gp-sem {display: flex; align-items: baseline; gap: 10px; margin: 24px 0 10px;}
.gp-sem .name {font-size: 1.2rem; font-weight: 800;}
.gp-sem .meta {color: #9A9A9A; font-size: .9rem;}
.gp-sem .meta b {color: #3B6FE0; font-weight: 800;}
.gp-grid {display: grid; grid-template-columns: repeat(auto-fill, minmax(170px, 1fr)); gap: 10px;}
.gp-block {border-radius: 14px; padding: 15px; min-height: 100px; display: flex;
  flex-direction: column; justify-content: space-between;}
.gp-block .nm {font-weight: 700; font-size: 1rem; line-height: 1.3;}
.gp-block .ft {display: flex; justify-content: space-between; align-items: baseline; font-size: .85rem;}
.gp-block .gr {font-size: 1.3rem; font-weight: 800;}
.gp-empty {text-align: center; padding: 44px 20px; background: #F4F7FF; border-radius: 18px;
  color: #9A9A9A; font-size: .95rem;}

/* 과목 등록 폼 (사이트 공통 글꼴) */
[data-testid="stForm"] {border: none; border-radius: 26px; padding: 30px 30px 24px; background: #F1F5FF;
  --gp-font: 'Pretendard', 'Apple SD Gothic Neo', sans-serif;}
[data-testid="stForm"] label p, [data-testid="stForm"] input, [data-testid="stForm"] [data-baseweb="select"] *,
[data-testid="stForm"] [data-testid="stAlert"] *, [data-testid="stForm"] [data-testid="stSliderThumbValue"],
[data-testid="stForm"] [data-testid="stTickBarMin"], [data-testid="stForm"] [data-testid="stTickBarMax"],
[data-testid="stForm"] button p {font-family: var(--gp-font); font-weight: 400;}
[data-testid="stForm"] label p {font-weight: 600;}
[data-testid="stForm"] label p {font-size: 1.02rem; color: #3A4F7A; letter-spacing: .01em;}
[data-testid="stForm"] [data-baseweb="input"], [data-testid="stForm"] [data-baseweb="base-input"],
[data-testid="stForm"] [data-baseweb="select"] > div {
  background: #FFFFFF; border: 1.5px solid #D3DFF8; border-radius: 14px; min-height: 48px;}
[data-testid="stForm"] [data-baseweb="input"] > div, [data-testid="stForm"] [data-baseweb="select"] > div > div,
[data-testid="stForm"] input {background: #FFFFFF;}
[data-testid="stForm"] input {font-size: 1.05rem; color: #1B2B4B; font-weight: 400;}
[data-testid="stForm"] input::placeholder {color: #9FB0D3;}
[data-testid="stForm"] [data-testid="stSlider"] {background: #FFFFFF; border-radius: 18px; padding: 12px 24px 8px;}
[data-testid="stForm"] [data-testid="stSliderThumbValue"] {font-size: 1.2rem; color: #3B6FE0;}
[data-testid="stForm"] [data-testid="stTickBarMin"], [data-testid="stForm"] [data-testid="stTickBarMax"] {
  color: #8EA0C4; font-size: .85rem;}
[data-testid="stForm"] [data-testid="stAlert"] {border-radius: 14px;}
[data-testid="stFormSubmitButton"] button, .stFormSubmitButton button {
  height: 56px; border-radius: 16px; border: none; background: #3B6FE0; color: #FFFFFF;
  box-shadow: 0 4px 0 #2A56B8; transition: transform .1s, box-shadow .1s;}
[data-testid="stFormSubmitButton"] button p, .stFormSubmitButton button p {
  font-family: 'Pretendard', 'Apple SD Gothic Neo', sans-serif; font-size: 1.1rem; font-weight: 700; letter-spacing: .04em;}
[data-testid="stFormSubmitButton"] button:hover, .stFormSubmitButton button:hover {background: #3263CF; color: #FFFFFF;}
[data-testid="stFormSubmitButton"] button:active, .stFormSubmitButton button:active {
  transform: translateY(3px); box-shadow: 0 1px 0 #2A56B8;}
[data-testid="stNumberInputStepUp"], [data-testid="stNumberInputStepDown"] {display: none;}
.gp-form-title {font-family: 'Pretendard', 'Apple SD Gothic Neo', sans-serif; font-size: 1.6rem; font-weight: 800; color: #1B2B4B;
  margin-bottom: 4px; letter-spacing: -.01em;}
.gp-form-sub {font-family: 'Pretendard', 'Apple SD Gothic Neo', sans-serif; font-size: 1rem; color: #7F90B5; margin-bottom: 18px;}
.gp-form-title span {display: inline-block; width: 12px; height: 12px; background: #3B6FE0;
  border-radius: 50%; margin-right: 12px; vertical-align: middle;}
[data-testid="stExpander"] {border: 1px solid #DDE6FA; border-radius: 14px; margin-top: 10px;}
[data-testid="stExpander"] summary {font-weight: 700; color: #555;}


/* 펼침(메가) 메뉴: 반투명 유리 패널이 위에서 내려오고 항목이 차례로 나타난다 */
.st-key-mega {position: fixed; top: 0; left: 0; right: 0; z-index: 999980;
  padding: calc(4.5rem + 30px) 0 44px; border-radius: 0 0 30px 30px;
  background: rgba(255,255,255,.9); backdrop-filter: blur(40px) saturate(1.8);
  -webkit-backdrop-filter: blur(40px) saturate(1.8); border-bottom: 1px solid rgba(25,31,40,.07);
  box-shadow: 0 24px 60px rgba(25,31,40,.12), inset 0 -1px 0 rgba(255,255,255,.6);
  clip-path: inset(0 0 100% 0 round 0 0 30px 30px); visibility: hidden; pointer-events: none;
  transition: clip-path .28s cubic-bezier(.4,0,.2,1), visibility 0s linear .3s;}
.stApp:has([data-testid="stHeader"]:hover, .st-key-topbar:hover) .st-key-mega, .st-key-mega:hover {
  clip-path: inset(0 0 0 0 round 0 0 30px 30px); visibility: visible; pointer-events: auto;
  transition: clip-path .55s cubic-bezier(.22,1,.36,1), visibility 0s;}
/* 열려 있는 동안 상단 바도 투명하게 녹아든다 */
.stApp:has(.st-key-mega:hover, .st-key-topbar:hover) [data-testid="stHeader"], [data-testid="stHeader"]:hover {
  background: transparent; border-bottom-color: transparent;}
/* 항목이 차르르 나타나는 효과 (열: --c, 줄: --i) */
.st-key-mega [data-testid="stColumn"] {--c: 0;}
.st-key-mega [data-testid="stColumn"]:nth-child(2) {--c: 1;}
.st-key-mega [data-testid="stColumn"]:nth-child(3) {--c: 2;}
.st-key-mega [data-testid="stColumn"]:nth-child(4) {--c: 3;}
.st-key-mega [data-testid="stColumn"]:nth-child(5) {--c: 4;}
.st-key-mega [data-testid="stColumn"] [data-testid="stElementContainer"] {--i: 0;
  opacity: 0; transform: translateY(-14px); transition: opacity .15s ease, transform .15s ease;}
.st-key-mega [data-testid="stColumn"] [data-testid="stElementContainer"]:nth-child(2) {--i: 1;}
.st-key-mega [data-testid="stColumn"] [data-testid="stElementContainer"]:nth-child(3) {--i: 2;}
.st-key-mega [data-testid="stColumn"] [data-testid="stElementContainer"]:nth-child(4) {--i: 3;}
.st-key-mega [data-testid="stColumn"] [data-testid="stElementContainer"]:nth-child(5) {--i: 4;}
.st-key-mega [data-testid="stColumn"] [data-testid="stElementContainer"]:nth-child(6) {--i: 5;}
.st-key-mega [data-testid="stColumn"] [data-testid="stElementContainer"]:nth-child(7) {--i: 6;}
.stApp:has([data-testid="stHeader"]:hover, .st-key-topbar:hover) .st-key-mega [data-testid="stElementContainer"],
.st-key-mega:hover [data-testid="stElementContainer"] {
  opacity: 1; transform: none;
  transition: opacity .45s ease, transform .55s cubic-bezier(.22,1,.36,1);
  transition-delay: calc(.12s + var(--c) * .07s + var(--i) * .06s);}
.st-key-mega [data-testid="stHorizontalBlock"] {max-width: 1100px; margin: 0 auto; gap: 24px; flex-wrap: nowrap;}
.st-key-mega [data-testid="stColumn"] {min-width: 0 !important; flex: 1 1 0 !important;}
.gp-mega-cap {color: #8B95A1; font-size: .92rem; margin-bottom: 16px;}
.st-key-mega [data-testid="stPageLink"] a {background: transparent; padding: 7px 0; min-height: 0;}
.st-key-mega [data-testid="stPageLink"] a:hover {background: transparent;}
.st-key-mega [data-testid="stPageLink"] a * {color: #191F28; font-size: 1.12rem; font-weight: 500;}
.st-key-mega [data-testid="stPageLink"] a:hover * {color: #3B6FE0;}


/* 표 · 학점 막대 · 성적 칩 */
.gp-table {width: 100%; border-collapse: collapse; font-size: .93rem;}
.gp-table th {text-align: left; color: #8B95A1; font-weight: 600; font-size: .8rem; padding: 10px 12px;
  border-bottom: 1.5px solid #191F28;}
.gp-table td {padding: 12px; border-bottom: 1px solid #F0F1F3;}
.gp-table .num {text-align: right; font-variant-numeric: tabular-nums;}
.gp-table tr.sum td {font-weight: 800; border-bottom: none; background: #F1F5FF;}
.gp-chip {display: inline-block; min-width: 34px; text-align: center; padding: 2px 10px; border-radius: 99px;
  font-size: .82rem; font-weight: 800;}
.gp-credit-row {display: flex; align-items: center; gap: 16px; margin: 12px 0;}
.gp-credit-row .s {width: 80px; font-weight: 700;}
.gp-credit-row .v {width: 64px; text-align: right; font-weight: 800; color: #2457C5;}
.gp-credit-row .bar {flex: 1; height: 14px; border-radius: 99px; overflow: hidden; background: #E6EEFF;}
.gp-credit-row .bar > div {height: 100%; background: #3B6FE0; border-radius: 99px;}


/* 필요 평점 확인: 목표별 카드 행 */
.gp-need {display: grid; grid-template-columns: 130px 1fr 150px 130px; gap: 28px; align-items: center;
  border-radius: 20px; padding: 22px 30px; margin-bottom: 12px;}
.gp-need .l {display: none; font-size: .8rem; font-weight: 600; opacity: .75; margin-bottom: 4px;}
.gp-need .big {font-size: 2.1rem; font-weight: 800; letter-spacing: -0.03em; line-height: 1.1;
  font-variant-numeric: tabular-nums;}
.gp-need .track {height: 12px; background: rgba(255,255,255,.85); border-radius: 99px; overflow: hidden;}
.gp-need .fill {height: 100%; border-radius: 99px; background: currentColor;}
.gp-need .scale {display: flex; justify-content: space-between; font-size: .75rem; opacity: .65; margin-top: 6px;}
.gp-need .hint {font-size: 1rem; font-weight: 700; margin-top: 10px;}
.gp-need .st {justify-self: end; background: rgba(255,255,255,.9); padding: 8px 16px; border-radius: 99px;
  font-weight: 800; font-size: .95rem; white-space: nowrap;}
.gp-need-head {display: grid; grid-template-columns: 130px 1fr 150px 130px; gap: 28px; padding: 0 30px 8px;
  color: #8B95A1; font-size: .8rem; font-weight: 600;}
@media (max-width: 760px) {
  .gp-need, .gp-need-head {grid-template-columns: 1fr 1fr; gap: 14px;}
  .gp-need-head {display: none;}
  .gp-need .l {display: block;}
  .gp-need .gg {grid-column: 1 / -1; order: 3;}
}

.gp-chart-note {background: #FFFBE6; border-radius: 14px; padding: 12px 16px; margin-bottom: 14px;
  font-size: .92rem; color: #6B5300;}

.gp-card, .gp-block, .gp-feature, .gp-need {border: 1px solid rgba(36, 87, 197, .08);}

/* 푸터 */
.gp-footer {margin-top: 64px; padding: 22px 0 6px; border-top: 1px solid #E6ECF8; color: #AAAAAA;
  font-size: .85rem; display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px;}
.gp-footer b {color: #666666;}

@media (max-width: 760px) {
  .st-key-topbar {left: auto; right: 4px; transform: none; width: calc(100vw - 178px);}
  .st-key-topbar [data-testid="stPageLink"] a * {font-size: .72rem; white-space: nowrap; letter-spacing: -0.03em;}
}
@media (max-width: 640px) {
  .block-container {padding: 4.5rem 1rem 2rem;}
  .gp-hero h1 {font-size: 2.3rem;}
}
""" + _tone_css() + "</style>"


def apply_style() -> None:
    """공통 CSS를 페이지에 주입한다."""
    st.markdown(_CSS, unsafe_allow_html=True)


def hero(caption: str, headline: str) -> None:
    """홈 상단 큰 소개 영역을 표시한다."""
    st.markdown(f'<div class="gp-hero"><div class="cap">{caption}</div><h1>{headline}</h1></div>',
                unsafe_allow_html=True)


def summary_card(gpa: str, max_gpa: str, credits: str, goal_credits: str) -> str:
    """학점 요약 카드 HTML을 만든다."""
    return (f'<div class="gp-summary"><h3>학점계산기</h3><div class="row">'
            f'<div><span class="k">평균 학점</span><span class="n">{gpa}</span><span class="m">/ {max_gpa}</span></div>'
            f'<div><span class="k">취득 학점</span><span class="n">{credits}</span>'
            f'<span class="m">/ {goal_credits}</span></div></div></div>')


def feature_card(title: str, desc: str, tone: int) -> str:
    """기능 안내 카드 HTML을 만든다."""
    return (f'<div class="gp-feature t{tone % len(TONES)}"><div class="tx"><div class="ti">{title}</div>'
            f'<div class="de">{desc}</div></div></div>')


def page_header(title: str, caption: str) -> None:
    """페이지 제목과 설명을 표시한다."""
    st.markdown(f'<div class="gp-section">{title}</div><div class="gp-desc">{caption}</div>',
                unsafe_allow_html=True)


def metric_card(label: str, value: str, sub: str = "", unit: str = "",
                ratio: float | None = None, tone: int = 0) -> str:
    """파스텔 지표 카드 HTML을 만든다. ratio(0~1)를 주면 진행 막대를 그린다."""
    bar = ""
    if ratio is not None:
        bar = f'<div class="gp-bar"><div style="width:{max(0, min(ratio, 1)) * 100:.0f}%"></div></div>'
    unit_html = f"<small>{unit}</small>" if unit else ""
    return (f'<div class="gp-card t{tone % len(TONES)}"><div class="gp-label">{label}</div>'
            f'<div class="gp-value tx">{value}{unit_html}</div>{bar}<div class="gp-sub">{sub}</div></div>')


def status_card(tone: int, title: str, value: str, message: str) -> str:
    """결과 상태 카드 HTML을 만든다."""
    return (f'<div class="gp-status t{tone}"><div class="tx"><div class="t">{title}</div>'
            f'<div class="v">{value}</div><div class="m">{message}</div></div></div>')


def course_block(index: int, name: str, credits: int, grade: str) -> str:
    """시간표 칸처럼 보이는 과목 블록 HTML을 만든다."""
    return (f'<div class="gp-block t{index % PASTEL_COUNT}"><div class="tx nm">{name}</div>'
            f'<div class="ft tx"><span>{credits}학점</span><span class="gr">{grade}</span></div></div>')


def semester_title(name: str, gpa: str, credits: int) -> str:
    """학기 제목 줄 HTML을 만든다."""
    return (f'<div class="gp-sem"><span class="name">{name}</span>'
            f'<span class="meta">평점 <b>{gpa}</b> · {credits}학점</span></div>')


def footer() -> None:
    """페이지 하단 푸터를 표시한다."""
    st.markdown('<div class="gp-footer"><span><b>GradePlan</b> · 대학생 성적 관리 및 학점 예측</span>'
                '<span>심화프로그래밍 13조</span></div>', unsafe_allow_html=True)


def empty_state(message: str) -> None:
    """데이터가 없을 때 안내 상자를 표시한다."""
    st.markdown(f'<div class="gp-empty">{message}</div>', unsafe_allow_html=True)


def grade_chip(grade: str) -> str:
    """성적을 파스텔 칩 HTML로 만든다."""
    bg, fg = TONES[{"A": 2, "B": 0, "C": 1, "D": 5, "F": 3}.get(grade[0], 0)]
    return f'<span class="gp-chip" style="background:{bg};color:{fg}">{grade}</span>'


def need_row(target: str, need: str, ratio: float, hint: str, status: str, tone: int) -> str:
    """목표별 필요 평점 카드 한 줄 HTML을 만든다."""
    return (f'<div class="gp-need t{tone}"><div class="tx"><span class="l">목표 누적 평점</span>'
            f'<span class="big">{target}</span></div>'
            f'<div class="gg tx"><div class="track"><div class="fill" style="width:{max(0, min(ratio, 1)) * 100:.0f}%">'
            f'</div></div><div class="scale"><span>0</span><span>4.5</span></div><div class="hint">{hint}</div></div>'
            f'<div class="tx"><span class="l">필요 평점</span><span class="big">{need}</span></div>'
            f'<div class="tx"><span class="st">{status}</span></div></div>')
