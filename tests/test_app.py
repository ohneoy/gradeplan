"""Streamlit 웹 애플리케이션 임포트 및 구성 검증 테스트."""

import app


def test_app_module_loaded() -> None:
    """Streamlit app.py 메인 모듈이 정상적으로 로드되는지 검증."""
    assert hasattr(app, "main")
    assert callable(app.main)
