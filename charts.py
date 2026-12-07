"""성적 통계 및 시각화 차트 생성 모듈."""

import matplotlib
import matplotlib.pyplot as plt
from calc import Course

# 헤드리스 환경을 위한 Matplotlib 백엔드 설정
matplotlib.use("Agg")

# 한글 폰트 설정 (Windows 기본 맑은 고딕 우선 적용)
plt.rcParams["font.family"] = ["Malgun Gothic", "NanumGothic", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False


def create_gpa_trend_chart(
    semesters: list[str],
    gpas: list[float],
    target_gpa: float | None = None,
) -> matplotlib.figure.Figure:
    """학기별 평점 변화 추이를 나타내는 꺾은선 그래프 Figure를 생성한다."""
    fig, ax = plt.subplots(figsize=(8, 4))

    ax.plot(
        semesters,
        gpas,
        marker="o",
        color="#2b5c8f",
        linewidth=2,
        markersize=6,
        label="학기 평점",
    )

    for i, gpa in enumerate(gpas):
        ax.text(
            i,
            gpa + 0.05,
            f"{gpa:.2f}",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
        )

    if target_gpa is not None:
        ax.axhline(
            y=target_gpa,
            color="#e05252",
            linestyle="--",
            linewidth=1.5,
            label=f"목표 평점 ({target_gpa:.2f})",
        )

    ax.set_title("학기별 평점 변화 추이", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("학기", fontsize=11)
    ax.set_ylabel("평점 (GPA)", fontsize=11)
    ax.set_ylim(0.0, 4.8)
    ax.grid(axis="y", linestyle=":", alpha=0.6)
    ax.legend(loc="lower right")

    fig.tight_layout()
    return fig


def create_grade_distribution_chart(
    courses: list[Course],
) -> matplotlib.figure.Figure:
    """수강 과목들의 등급 분포를 나타내는 막대 그래프 Figure를 생성한다."""
    grade_counts: dict[str, int] = {}
    for course in courses:
        g = course.grade.upper()
        grade_counts[g] = grade_counts.get(g, 0) + 1

    grades_order = ["A+", "A0", "B+", "B0", "C+", "C0", "D+", "D0", "F", "P"]
    labels = [g for g in grades_order if g in grade_counts]
    counts = [grade_counts[g] for g in labels]

    fig, ax = plt.subplots(figsize=(7, 3.5))
    bars = ax.bar(labels, counts, color="#4c78a8", width=0.5)

    for bar in bars:
        height = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            height + 0.05,
            f"{int(height)}",
            ha="center",
            va="bottom",
            fontsize=10,
        )

    ax.set_title("과목 등급 분포", fontsize=13, fontweight="bold", pad=10)
    ax.set_xlabel("성적 등급", fontsize=10)
    ax.set_ylabel("과목 수", fontsize=10)
    ax.set_ylim(0, max(counts, default=1) + 1)
    ax.grid(axis="y", linestyle=":", alpha=0.5)

    fig.tight_layout()
    return fig


def semester_gpa_figure(
    points: list[tuple[str, float | None]],
) -> matplotlib.figure.Figure:
    """(학기, 평점) 목록으로 학기별 평점 그래프를 만든다. 평점이 없는 학기는 건너뛴다."""
    valid = [(sem, gpa) for sem, gpa in points if gpa is not None]
    fig = create_gpa_trend_chart([s for s, _ in valid], [g for _, g in valid])
    plt.close(fig)  # 그래프를 계속 만들어도 메모리가 쌓이지 않게 닫아 둔다
    return fig