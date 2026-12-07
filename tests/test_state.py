"""화면 입력 검증(ui/state.py)과 앱 로드 테스트. 기대값은 제안서 규칙으로 손으로 정했다."""
from pathlib import Path
from types import SimpleNamespace

import pytest

import db
from ui import state

APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


@pytest.fixture(autouse=True)
def isolated_db(monkeypatch: pytest.MonkeyPatch) -> None:
    """테스트가 사용자의 실제 gradeplan.db를 읽거나 덮어쓰지 않게 막는다."""
    monkeypatch.setattr(db, "save_semester_courses", lambda *args, **kwargs: None)
    monkeypatch.setattr(db, "load_all_courses", lambda *args, **kwargs: {})
    monkeypatch.setattr(db, "save_timetable", lambda *args, **kwargs: None)
    monkeypatch.setattr(db, "load_timetable", lambda *args, **kwargs: [])


@pytest.fixture
def fake_session(monkeypatch: pytest.MonkeyPatch) -> SimpleNamespace:
    """Streamlit 실행 없이 쓸 수 있는 가짜 세션 상태를 끼워 넣는다."""
    session = SimpleNamespace(records={})
    monkeypatch.setattr(state.st, "session_state", session)
    return session


def test_정상_입력은_오류가_없다() -> None:
    """제안서 예시 과목(심화프로그래밍 3학점 A+)은 통과한다."""
    assert state.validate("심화프로그래밍", 3, "A+") is None


@pytest.mark.parametrize("credits", [1, 4])
def test_경계_학점_1과_4는_허용한다(credits: int) -> None:
    """이수 학점 허용 범위(1~4)의 양 끝값은 통과한다."""
    assert state.validate("미분적분학", credits, "A0") is None


@pytest.mark.parametrize("credits", [0, 5])
def test_경계_밖_학점은_오류_메시지를_준다(credits: int) -> None:
    """1~4를 벗어난 학점은 범위 안내 메시지를 돌려준다."""
    assert "1~4" in state.validate("미분적분학", credits, "A0")


@pytest.mark.parametrize("name", ["", "   "])
def test_오류_빈_과목명은_거절한다(name: str) -> None:
    """과목명이 비어 있거나 공백뿐이면 과목명 안내 메시지를 준다."""
    assert "과목명" in state.validate(name, 3, "A+")


def test_오류_없는_등급은_거절한다() -> None:
    """등급표에 없는 성적은 성적 선택 안내 메시지를 준다."""
    assert "성적" in state.validate("대학영어1", 3, "Z")


def test_추가한_과목은_공백을_지우고_저장된다(fake_session: SimpleNamespace) -> None:
    """과목명 앞뒤 공백은 지우고, 학점은 정수로 저장한다."""
    assert state.add_course("2026-2", "  심화프로그래밍 ", 3, "A+") is None
    assert fake_session.records["2026-2"] == [{"name": "심화프로그래밍", "credits": 3, "grade": "A+"}]


def test_같은_학기_중복_과목명은_등록하지_않는다(fake_session: SimpleNamespace) -> None:
    """같은 학기에 같은 과목명을 또 넣으면 경고 메시지를 주고 추가하지 않는다."""
    state.add_course("2026-2", "미분적분학", 3, "A0")
    message = state.add_course("2026-2", "미분적분학", 3, "A+")
    assert "이미" in message
    assert len(fake_session.records["2026-2"]) == 1


def test_다른_학기에는_같은_과목명을_등록할_수_있다(fake_session: SimpleNamespace) -> None:
    """중복 검사는 같은 학기 안에서만 한다."""
    state.add_course("2026-1", "대학영어1", 3, "A+")
    assert state.add_course("2026-2", "대학영어1", 3, "A+") is None


def test_표_수정에_중복이_있으면_교체하지_않는다(fake_session: SimpleNamespace) -> None:
    """수정한 표에 같은 과목명이 둘이면 오류를 주고 기존 데이터를 유지한다."""
    state.add_course("2026-2", "미분적분학", 3, "A0")
    rows = [{"name": "A", "credits": 3, "grade": "A+"}, {"name": "A", "credits": 3, "grade": "B+"}]
    assert "동일한 과목명" in state.replace_semester("2026-2", rows)
    assert fake_session.records["2026-2"][0]["name"] == "미분적분학"


def test_앱이_오류_없이_로드된다() -> None:
    """앱 첫 화면이 예외 없이 그려진다(임시 코드든 팀 코드든 연결이 깨지면 여기서 잡힌다)."""
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file(str(APP_PATH), default_timeout=60).run()
    assert not app.exception
