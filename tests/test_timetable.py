"""시간표(성적 미정 과목) 저장·입력 테스트. DB는 임시 파일 또는 가짜 함수를 쓴다."""
from pathlib import Path
from types import SimpleNamespace

import pytest

import db
from calc import Course
from ui import state


@pytest.fixture
def session(monkeypatch: pytest.MonkeyPatch) -> SimpleNamespace:
    """가짜 세션을 끼우고 실제 DB 저장을 막는다."""
    fake = SimpleNamespace(records={}, timetable=[])
    monkeypatch.setattr(state.st, "session_state", fake)
    monkeypatch.setattr(db, "save_timetable", lambda *args, **kwargs: None)
    return fake


def test_시간표를_저장하고_다시_불러온다(tmp_path: Path) -> None:
    """성적 없이 과목명과 학점만 저장된다."""
    path = str(tmp_path / "t.db")
    db.save_timetable([Course("심화프로그래밍", 3, ""), Course("미분적분학", 2, "")], path)
    loaded = db.load_timetable(path)
    assert [(c.name, c.credits, c.grade) for c in loaded] == [("심화프로그래밍", 3, ""), ("미분적분학", 2, "")]


def test_다시_저장하면_덮어쓰고_성적_기록은_건드리지_않는다(tmp_path: Path) -> None:
    """시간표와 성적 기록은 서로 다른 저장 공간이다."""
    path = str(tmp_path / "t.db")
    db.save_semester_courses("2025-1", [Course("가", 3, "A+")], path)
    db.save_timetable([Course("나", 3, "")], path)
    db.save_timetable([], path)
    assert db.load_timetable(path) == []
    assert [c.name for c in db.load_all_courses(path)["2025-1"]] == ["가"]


def test_정상_추가하면_공백을_지워_저장한다(session: SimpleNamespace) -> None:
    """과목명 앞뒤 공백은 지운다."""
    assert state.add_planned(" 심화프로그래밍 ", 3) is None
    assert session.timetable == [{"name": "심화프로그래밍", "credits": 3}]


@pytest.mark.parametrize("name, credits", [("", 3), ("  ", 3), ("가", 0), ("가", 5)])
def test_빈_이름과_범위_밖_학점은_거절한다(session: SimpleNamespace, name: str, credits: int) -> None:
    """학점은 1~4만 허용한다."""
    assert state.add_planned(name, credits)
    assert session.timetable == []


def test_중복_과목명은_거절한다(session: SimpleNamespace) -> None:
    """같은 시간표에 같은 과목을 두 번 넣지 않는다."""
    state.add_planned("가", 3)
    assert "이미" in state.add_planned("가", 2)
    assert "동일한" in state.replace_planned([{"name": "나", "credits": 3}, {"name": "나", "credits": 3}])
    assert [r["name"] for r in session.timetable] == ["가"]
