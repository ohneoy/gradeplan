"""화면 공통 상수."""

GRADUATION_CREDITS = 130  # 졸업 이수 학점(학교 기준에 맞게 팀이 확정)
YEAR_MIN, YEAR_MAX, YEAR_DEFAULT = 2000, 2100, 2026  # 과목 등록 학년도 범위와 기본값
MAX_PREV_CREDITS = 200  # 기존 학점 입력 상한
MAX_THIS_CREDITS = 30  # 이번 학기 학점 입력 상한
DEFAULT_TARGET_GPA = 4.00  # 목표 누적 평점 기본값
GPA_STEP = 0.01  # 평점 입력 단위
SEMESTER_CREDIT_BAR_SCALE = 24  # 학기별 학점 막대가 가득 차는 기준 학점
COMBO_DEFAULT_LOW, COMBO_DEFAULT_HIGH = "B0", "A+"  # 성적 조합 찾기의 기본 성적 범위
COMBO_SAMPLE_COURSES = 3  # 등록한 과목이 없을 때 보여 줄 예시 과목 수
COMBO_DEFAULT_CREDITS = 3
