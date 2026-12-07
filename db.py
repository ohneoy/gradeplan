"""SQLite 데이터베이스 연동 모듈."""

import sqlite3
from contextlib import closing
from pathlib import Path

from calc import Course

DEFAULT_DB_PATH: str = str(Path(__file__).parent / "gradeplan.db")


def get_connection(db_path: str = DEFAULT_DB_PATH) -> sqlite3.Connection:
    """SQLite 데이터베이스 연결 객체를 생성하여 반환한다."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str = DEFAULT_DB_PATH) -> None:
    """성적 저장에 필요한 SQLite 테이블을 생성하고 초기화한다."""
    with closing(get_connection(db_path)) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                semester TEXT NOT NULL,
                name TEXT NOT NULL,
                credits INTEGER NOT NULL,
                grade TEXT NOT NULL
            )
            """
        )
        cursor.execute(
            "CREATE TABLE IF NOT EXISTS timetable "
            "(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, credits INTEGER NOT NULL)"
        )
        conn.commit()


def save_semester_courses(
    semester: str,
    courses: list[Course],
    db_path: str = DEFAULT_DB_PATH,
) -> None:
    """특정 학기의 과목 목록을 데이터베이스에 저장한다. (기존 데이터는 덮어씀)"""
    init_db(db_path)
    with closing(get_connection(db_path)) as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM courses WHERE semester = ?", (semester,))
        for course in courses:
            cursor.execute(
                """
                INSERT INTO courses (semester, name, credits, grade)
                VALUES (?, ?, ?, ?)
                """,
                (semester, course.name, course.credits, course.grade),
            )
        conn.commit()


def load_semester_courses(
    semester: str,
    db_path: str = DEFAULT_DB_PATH,
) -> list[Course]:
    """특정 학기에 저장된 과목 목록을 데이터베이스에서 불러온다."""
    init_db(db_path)
    with closing(get_connection(db_path)) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT name, credits, grade FROM courses WHERE semester = ? ORDER BY id ASC",
            (semester,),
        )
        rows = cursor.fetchall()
        return [
            Course(name=row["name"], credits=int(row["credits"]), grade=row["grade"])
            for row in rows
        ]


def load_all_courses(db_path: str = DEFAULT_DB_PATH) -> dict[str, list[Course]]:
    """모든 학기의 과목 목록을 학기별 딕셔너리로 불러온다."""
    init_db(db_path)
    with closing(get_connection(db_path)) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT semester, name, credits, grade FROM courses ORDER BY semester ASC, id ASC"
        )
        rows = cursor.fetchall()
        result: dict[str, list[Course]] = {}
        for row in rows:
            sem = row["semester"]
            if sem not in result:
                result[sem] = []
            result[sem].append(
                Course(
                    name=row["name"],
                    credits=int(row["credits"]),
                    grade=row["grade"],
                )
            )
        return result


def get_all_semesters(db_path: str = DEFAULT_DB_PATH) -> list[str]:
    """데이터베이스에 등록된 모든 학기 명칭 목록을 반환한다."""
    init_db(db_path)
    with closing(get_connection(db_path)) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT semester FROM courses ORDER BY semester ASC")
        rows = cursor.fetchall()
        return [row["semester"] for row in rows]


def delete_semester(semester: str, db_path: str = DEFAULT_DB_PATH) -> None:
    """특정 학기의 성적 데이터를 데이터베이스에서 삭제한다."""
    init_db(db_path)
    with closing(get_connection(db_path)) as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM courses WHERE semester = ?", (semester,))
        conn.commit()


def save_timetable(courses: list[Course], db_path: str = DEFAULT_DB_PATH) -> None:
    """수강 중(성적 미정)인 시간표 과목을 저장한다. (기존 시간표는 덮어씀)"""
    init_db(db_path)
    with closing(get_connection(db_path)) as conn:
        conn.execute("DELETE FROM timetable")
        conn.executemany(
            "INSERT INTO timetable (name, credits) VALUES (?, ?)",
            [(course.name, course.credits) for course in courses],
        )
        conn.commit()


def load_timetable(db_path: str = DEFAULT_DB_PATH) -> list[Course]:
    """저장된 시간표 과목을 불러온다. 성적은 아직 없으므로 빈 문자열이다."""
    init_db(db_path)
    with closing(get_connection(db_path)) as conn:
        rows = conn.execute("SELECT name, credits FROM timetable ORDER BY id ASC").fetchall()
        return [Course(name=row["name"], credits=int(row["credits"]), grade="") for row in rows]
