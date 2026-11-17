# AI 작업 로그

## [2026-11-17 23:52] 목표 학점 역산 및 성적 시뮬레이션 모듈 구현
- 요청: AGENTS.md 규칙을 준수하여 목표 학점 역산과 성적 시뮬레이션 모듈을 명세서 기준으로 구현하고, 테스트를 위한 타 모듈 임시 수정 및 docs/AI_LOG.md 기록 작성
- 답변: 요구사항 명세서 및 5번 학점 계산 규칙에 맞춰 `core/goal.py`와 `core/simulation.py`를 순수 함수로 구현했습니다. 4.5 만점 체계, P/F 제외, 분모 0 오류 처리, 경계 조건(만점 초과, 0 이하 등)을 처리하고 테스트 및 실행을 위해 `core/grade.py`와 `calc.py`에 Course 데이터클래스 및 기본 계산 로직을 임시 구현했습니다. TDD 절차에 따라 기획서 예시 및 정상·경계·오류 케이스에 대한 단위 테스트를 작성해 신뢰성을 확보했습니다.
- 변경 파일: core/__init__.py, core/goal.py, core/grade.py, core/simulation.py, simulation.py, calc.py, tests/test_goal.py, tests/test_simulation.py, docs/AI_LOG.md
- 결과: pytest 15개 테스트 실행 및 15개 전체 통과 (tests/test_goal.py 9개 통과, tests/test_simulation.py 6개 통과)
- 후속 조치: UI(Streamlit) 및 데이터베이스 연동 작업 진행 시 simulation 및 goal 모듈 연계 필요, core/grade.py 및 calc.py 임시 구현부는 학점 계산 담당자가 구현 완료 시 동기화/대체 필요

## [2026-11-17 23:59] 원격 저장소 푸시 요청 처리
- 요청: 작업 내용 원격 저장소로 push 요청
- 답변: 원격 저장소(origin) 등록 여부를 확인했으나 현재 로컬 Git 저장소에 remote URL이 설정되어 있지 않아 푸시가 실패했음을 확인하고, 사용자에게 원격 저장소 URL 정보 요청 및 등록 안내
- 변경 파일: docs/AI_LOG.md
- 결과: `git push -u origin feature/goal-simulation` 실행 시 'origin' does not appear to be a git repository 오류 발생으로 실패
- 후속 조치: 사용자가 제공하는 원격 저장소 주소를 `git remote add origin <URL>`로 등록한 후 `git push -u origin feature/goal-simulation` 재시도
