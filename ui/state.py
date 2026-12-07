"""st.session_state 기반 상태 관리."""
import streamlit as st

import db
from ui.services import Course, GRADES


def init_state() -> None:
    """세션 상태 기본값을 만들고, 처음 한 번 DB에서 저장된 과목을 불러온다."""
    if "records" not in st.session_state:
        st.session_state.records = {  # {학기: [{name, credits, grade}]}
            sem: [{"name": c.name, "credits": c.credits, "grade": c.grade} for c in courses]
            for sem, courses in db.load_all_courses().items()
        }


def _save(semester: str) -> None:
    """해당 학기의 현재 과목을 DB에 저장한다."""
    db.save_semester_courses(semester, courses_of(semester))


def semesters() -> list[str]:
    """등록된 학기를 정렬해 반환한다."""
    return sorted(st.session_state.records)


def courses_of(semester: str) -> list[Course]:
    """학기의 과목을 Course 목록으로 반환한다."""
    return [Course(**r) for r in st.session_state.records.get(semester, [])]


def course_groups(sems: list[str] | None = None) -> list[list[Course]]:
    """학기 순서대로 학기별 과목 묶음을 반환한다."""
    return [courses_of(s) for s in (semesters() if sems is None else sems)]


def all_courses() -> list[Course]:
    """전체 학기의 과목을 반환한다."""
    return [c for s in semesters() for c in courses_of(s)]


def validate(name: str, credits: int, grade: str) -> str | None:
    """과목 입력값을 검증하고 오류 메시지를 반환한다."""
    if not name or not name.strip():
        return "과목명을 입력해 주세요."
    if credits not in (1, 2, 3, 4):
        return "이수 학점은 1~4의 정수만 가능합니다."
    if grade not in GRADES:
        return "성적 등급을 선택해 주세요."
    return None


def add_course(semester: str, name: str, credits: int, grade: str) -> str | None:
    """과목을 추가하고 실패 시 사유를 반환한다."""
    if err := validate(name, credits, grade):
        return err
    rows = st.session_state.records.setdefault(semester, [])
    if any(r["name"] == name.strip() for r in rows):
        return f"{semester}에 '{name.strip()}' 과목이 이미 있습니다."
    rows.append({"name": name.strip(), "credits": int(credits), "grade": grade})
    _save(semester)
    return None


def replace_semester(semester: str, rows: list[dict]) -> str | None:
    """학기 과목을 통째로 교체한다. 검증 실패 시 교체하지 않는다."""
    names = [r["name"].strip() if r["name"] else "" for r in rows]
    for r in rows:
        if err := validate(r["name"] or "", r["credits"], r["grade"]):
            return err
    if len(set(names)) != len(names):
        return "같은 학기에 동일한 과목명이 있습니다."
    st.session_state.records[semester] = [
        {"name": n, "credits": int(r["credits"]), "grade": r["grade"]}
        for n, r in zip(names, rows)]
    _save(semester)
    return None