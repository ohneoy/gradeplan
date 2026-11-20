"""SQLite 데이터베이스 모듈 단위 테스트."""

from core.grade import Course
from db import (
    delete_semester,
    get_all_semesters,
    init_db,
    load_all_courses,
    load_semester_courses,
    save_semester_courses,
)


def test_db_save_and_load(tmp_path: any) -> None:
    """학기별 과목 저장 및 불러오기 테스트."""
    db_file = str(tmp_path / "test_gradeplan.db")
    init_db(db_file)

    courses = [
        Course(name="알고리즘", credits=3.0, grade="A+"),
        Course(name="운영체제", credits=3.0, grade="A0"),
    ]
    save_semester_courses("2026-1", courses, db_file)

    loaded = load_semester_courses("2026-1", db_file)
    assert len(loaded) == 2
    assert loaded[0].name == "알고리즘"
    assert loaded[0].credits == 3.0
    assert loaded[0].grade == "A+"
    assert loaded[1].name == "운영체제"


def test_db_multiple_semesters_and_delete(tmp_path: any) -> None:
    """다중 학기 저장, 조회, 삭제 테스트."""
    db_file = str(tmp_path / "test_gradeplan2.db")

    c1 = [Course(name="수학", credits=3.0, grade="B+")]
    c2 = [Course(name="물리", credits=3.0, grade="A0")]

    save_semester_courses("2025-1", c1, db_file)
    save_semester_courses("2025-2", c2, db_file)

    semesters = get_all_semesters(db_file)
    assert "2025-1" in semesters
    assert "2025-2" in semesters

    all_courses = load_all_courses(db_file)
    assert len(all_courses) == 2
    assert len(all_courses["2025-1"]) == 1

    delete_semester("2025-1", db_file)
    semesters_after = get_all_semesters(db_file)
    assert "2025-1" not in semesters_after
    assert "2025-2" in semesters_after
