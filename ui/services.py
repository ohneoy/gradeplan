"""UI가 사용하는 core/db 연결 지점.

core/·db/ 모듈이 합쳐지면 이 파일의 import만 실제 모듈로 교체한다.
그 전에는 ui/_fallback.py의 임시 구현으로 화면을 확인한다.
"""
from ui import _fallback as impl

GRADES = impl.GRADES
MAX_GPA = impl.MAX_GPA
Course = impl.Course
semester_gpa = impl.semester_gpa
cumulative_gpa = impl.cumulative_gpa
required_gpa = impl.required_gpa
simulate_semester = impl.simulate_semester

try:  # 그래프 담당(db/) 모듈이 합쳐지면 자동으로 연결된다.
    from db.charts import semester_gpa_figure  # (학기, 평점) 목록 -> matplotlib Figure
except ImportError:
    semester_gpa_figure = None
