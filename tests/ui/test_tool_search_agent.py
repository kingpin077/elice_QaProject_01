# -*- coding: utf-8 -*-
"""
에이전트 탐색 기능에 대한 UI 시나리오 테스트 스크립트.
SA-001 ~
"""
"""
pytest -m smoke tests/ui/test_tool_search_agent.py //smoke 테스트만 빠르게 실행
pytest -m "not smoke" tests/ui/test_tool_search_agent.py //smoke 테스트 제외 실행(비중요 케이스만)
pytest tests/ui/test_tool_search_agent.py
allure serve allure-results // 전체 실행 + Allure 리포트 생성
"""

import pytest
import allure
import logging
from pathlib import Path
from pages.search_agent_page import FindAgentPage
from pages.search_agent_builder_page import AgentBuilderPage
from pages.search_agent_my_page import MyAgentsPage

PROJECT_ROOT   = Path(__file__).parent.parent.parent
IMAGE_FILE     = PROJECT_ROOT / "test_upload_file" / "test_file.jpg"
MOD_FILE       = PROJECT_ROOT / "test_upload_file" / "test_file_mod.jpg"
KNOWLEDGE_FILE = PROJECT_ROOT / "test_upload_file" / "agent_test_file.txt"
PDF_FILE       = PROJECT_ROOT / "test_upload_file" / "test_file.pdf"
XLSX_FILE      = PROJECT_ROOT / "test_upload_file" / "학생 데이터.xlsx"

logger = logging.getLogger(__name__)


class _AgentCleanupBase:
    """단일 에이전트 teardown이 필요한 테스트 클래스의 공통 base."""

    _AGENT_NAME = ""

    @pytest.fixture(autouse=True)
    def cleanup(self, logged_in_driver, base_url):
        yield
        search_agent_page = FindAgentPage(logged_in_driver, base_url)
        my_agents_page = MyAgentsPage(logged_in_driver, base_url)
        search_agent_page.open()
        search_agent_page.click_my_agents()
        if my_agents_page.is_agent_visible(self._AGENT_NAME):
            my_agents_page.delete_agent(self._AGENT_NAME)


@pytest.mark.smoke
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("에이전트")
@allure.story("에이전트 탐색")
class TestFindAgentPageLoad:
    """에이전트 탐색 페이지 로드 검증"""

    @allure.title("[SA-001] 에이전트 탐색 페이지 정상 로드 확인")
    def test_sa001_page_loaded(self, logged_in_driver, base_url):
        """
        [SA-001] 사이드바에서 '에이전트 탐색' 클릭 시
        에이전트 탐색 페이지가 정상적으로 로드되어야 한다.
        """
        search_agent_page = FindAgentPage(logged_in_driver, base_url)

        search_agent_page.open()

        assert search_agent_page.is_page_loaded(), \
            "[실패] 에이전트 탐색 페이지 타이틀이 표시되지 않습니다."

        current_url = logged_in_driver.current_url
        assert "/ai-helpy-chat/agents" in current_url, \
            f"[실패] 에이전트 탐색 페이지 URL이 올바르지 않습니다. 현재 URL: {current_url}"

        assert search_agent_page.is_search_input_visible(), \
            "[실패] 에이전트 검색 입력창이 표시되지 않습니다."

        assert search_agent_page.has_agent_cards(), \
            "[실패] 에이전트 카드 목록이 표시되지 않습니다."

        logger.info(f"에이전트 탐색 페이지 정상 로드 확인. URL: {current_url}")


@allure.severity(allure.severity_level.NORMAL)
@allure.feature("에이전트")
@allure.story("에이전트 만들기 네비게이션")
class TestFindAgentBuilderNavigation:
    """에이전트 만들기 페이지 이동 및 뒤로가기 검증"""

    @allure.title("[SA-002] 만들기 버튼 클릭 후 뒤로가기 시 에이전트 탐색 페이지 복귀 확인")
    def test_sa002_builder_navigation_and_back(self, logged_in_driver, base_url):
        """
        [SA-002] 에이전트 탐색 페이지에서 '만들기' 버튼 클릭 시 빌더 페이지로 이동되고,
        뒤로가기 버튼 클릭 시 에이전트 탐색 페이지로 정상 복귀되어야 한다.
        """
        search_agent_page = FindAgentPage(logged_in_driver, base_url)
        builder_page = AgentBuilderPage(logged_in_driver, base_url)

        search_agent_page.open()
        search_agent_page.click_make_agent()

        builder_url = logged_in_driver.current_url
        assert "/ai-helpy-chat/agents/" in builder_url and "/builder" in builder_url, \
            f"[실패] 에이전트 빌더 페이지로 이동되지 않았습니다. 현재 URL: {builder_url}"

        builder_page.click_back()

        assert search_agent_page.is_page_loaded(), \
            "[실패] 뒤로가기 후 에이전트 탐색 페이지로 복귀되지 않았습니다."

        current_url = logged_in_driver.current_url
        assert "/builder" not in current_url, \
            f"[실패] 에이전트 탐색 페이지 URL이 아닙니다. 현재 URL: {current_url}"

        logger.info(f"빌더 이동({builder_url}) → 뒤로가기 → 탐색 페이지 복귀({current_url}) 확인")


@allure.severity(allure.severity_level.TRIVIAL)
@allure.feature("에이전트")
@allure.story("내 에이전트 네비게이션")
class TestFindAgentMyAgentsNavigation:
    """내 에이전트 페이지 이동 및 뒤로가기 검증"""

    @allure.title("[SA-003] 내 에이전트 페이지에서 뒤로가기 클릭 시 에이전트 탐색 페이지 복귀 확인")
    def test_sa003_my_agents_back(self, logged_in_driver, base_url):
        """
        [SA-003] 내 에이전트 페이지에서 뒤로가기 클릭 시
        에이전트 탐색 페이지로 정상 복귀되어야 한다.
        """
        search_agent_page = FindAgentPage(logged_in_driver, base_url)
        my_agents_page = MyAgentsPage(logged_in_driver, base_url)

        search_agent_page.open()
        search_agent_page.click_my_agents()

        my_agents_url = logged_in_driver.current_url
        assert "/ai-helpy-chat/agents/mine" in my_agents_url, \
            f"[실패] 내 에이전트 페이지로 이동되지 않았습니다. 현재 URL: {my_agents_url}"

        my_agents_page.click_back()

        assert search_agent_page.is_page_loaded(), \
            "[실패] 뒤로가기 후 에이전트 탐색 페이지로 복귀되지 않았습니다."

        current_url = logged_in_driver.current_url
        logger.info(f"내 에이전트 이동({my_agents_url}) → 뒤로가기 → 탐색 페이지 복귀({current_url}) 확인")

    @allure.title("[SA-004] 내 에이전트 페이지에서 만들기 버튼 클릭 시 빌더 페이지 이동 확인")
    def test_sa004_my_agents_to_builder(self, logged_in_driver, base_url):
        """
        [SA-004] 내 에이전트 페이지에서 만들기 버튼 클릭 시
        에이전트 빌더 페이지로 정상 이동되어야 한다.
        """
        search_agent_page = FindAgentPage(logged_in_driver, base_url)
        my_agents_page = MyAgentsPage(logged_in_driver, base_url)

        search_agent_page.open()
        search_agent_page.click_my_agents()

        my_agents_url = logged_in_driver.current_url
        assert "/ai-helpy-chat/agents/mine" in my_agents_url, \
            f"[실패] 내 에이전트 페이지로 이동되지 않았습니다. 현재 URL: {my_agents_url}"

        my_agents_page.click_make_agent()

        current_url = logged_in_driver.current_url
        assert "/ai-helpy-chat/agents/" in current_url and "/builder" in current_url, \
            f"[실패] 내 에이전트 페이지의 만들기 버튼으로 빌더 페이지 이동에 실패했습니다. 현재 URL: {current_url}"

        logger.info(f"내 에이전트({my_agents_url}) → 만들기 → 빌더({current_url}) 확인")


@allure.severity(allure.severity_level.NORMAL)
@allure.feature("에이전트")
@allure.story("에이전트 제작")
class TestAgentBuilderValidation:
    """에이전트 만들기 버튼 유효성 검증"""

    @allure.title("[SA-005] 에이전트 만들기 버튼 필수 항목(이름·규칙) 입력 검증")
    def test_sa005_create_button_requires_name_and_rules(self, logged_in_driver, base_url):
        """
        [SA-005] 이름과 규칙 중 하나라도 비어 있으면 만들기 버튼이 비활성화되고,
        둘 다 입력 시에만 만들기 버튼이 활성화되어야 한다.
        """
        search_agent_page = FindAgentPage(logged_in_driver, base_url)
        builder_page = AgentBuilderPage(logged_in_driver, base_url)

        search_agent_page.open()
        search_agent_page.click_make_agent()
        builder_page.click_form_tab()

        # 1. 이름·규칙 모두 비어있을 때 만들기 버튼 비활성화
        assert not builder_page.is_create_button_enabled(), \
            "[실패] 이름·규칙 미입력 상태에서 만들기 버튼이 활성화되어 있습니다."
        logger.info("[1/4] 이름·규칙 미입력 → 만들기 버튼 비활성화 확인")

        # 2. 이름만 입력 시 만들기 버튼 비활성화
        builder_page.enter_name("테스트")
        assert not builder_page.is_create_button_enabled(), \
            "[실패] 이름만 입력(규칙 미입력) 상태에서 만들기 버튼이 활성화되어 있습니다."
        logger.info("[2/4] 이름만 입력(규칙 미입력) → 만들기 버튼 비활성화 확인")

        # 3. 이름 지우고 규칙만 입력 시 만들기 버튼 비활성화
        builder_page.clear_name()
        builder_page.enter_system_prompt("테스트")
        assert not builder_page.is_create_button_enabled(), \
            "[실패] 규칙만 입력(이름 미입력) 상태에서 만들기 버튼이 활성화되어 있습니다."
        logger.info("[3/4] 규칙만 입력(이름 미입력) → 만들기 버튼 비활성화 확인")

        # 4. 이름·규칙 둘 다 입력 시 만들기 버튼 활성화 (React validation 처리 대기)
        builder_page.clear_system_prompt()
        builder_page.enter_name("테스트")
        builder_page.enter_system_prompt("테스트")
        assert builder_page.wait_for_create_button_enabled(), \
            "[실패] 이름·규칙 모두 입력 후에도 만들기 버튼이 비활성화 상태입니다."
        logger.info("[4/4] 이름·규칙 모두 입력 → 만들기 버튼 활성화 확인")


@pytest.mark.smoke
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("에이전트")
@allure.story("에이전트 제작")
class TestAgentCreation(_AgentCleanupBase):
    """에이전트 생성 및 목록 검증"""

    _AGENT_NAME  = "SA-006_테스트에이전트"
    _AGENT_RULES = "SA-006_테스트규칙"

    @allure.title("[SA-006] 에이전트 생성 후 내 에이전트 목록 확인 및 설정 검증")
    def test_sa006_create_and_verify_agent(self, logged_in_driver, base_url):
        """
        [SA-006] 이름·규칙 입력 후 만들기 → 나만 보기 저장 → 내 에이전트 목록에서 확인 →
        수정하기 클릭 후 입력했던 이름·규칙과 일치하는지 검증한다.
        """
        search_agent_page = FindAgentPage(logged_in_driver, base_url)
        builder_page    = AgentBuilderPage(logged_in_driver, base_url)
        my_agents_page  = MyAgentsPage(logged_in_driver, base_url)

        # 빌더 진입 및 폼 작성
        search_agent_page.open()
        search_agent_page.click_make_agent()
        builder_page.click_form_tab()
        builder_page.enter_name(self._AGENT_NAME)
        builder_page.enter_system_prompt(self._AGENT_RULES)
        assert builder_page.wait_for_create_button_enabled(), \
            "[실패] 이름·규칙 입력 후에도 만들기 버튼이 비활성화 상태입니다."
        logger.info("[1/5] 빌더 진입 및 이름·규칙 입력 완료")

        # 만들기 클릭 → 공개 설정 다이얼로그 → 나만 보기 저장
        builder_page.click_create()
        builder_page.select_private_and_save()
        logger.info("[2/5] 만들기 버튼 클릭 → 나만 보기 저장 완료")

        # 뒤로가기 → 에이전트 탐색 페이지 복귀 → 내 에이전트 이동
        builder_page.click_back()
        search_agent_page.click_my_agents()
        logger.info("[3/5] 뒤로가기 → 에이전트 탐색 → 내 에이전트 이동 완료")

        # 목록 스크롤 후 생성된 에이전트 확인
        my_agents_page.scroll_to_bottom()
        assert my_agents_page.is_agent_visible(self._AGENT_NAME), \
            f"[실패] '{self._AGENT_NAME}' 에이전트가 목록에 없습니다."
        logger.info(f"[4/5] 스크롤 후 '{self._AGENT_NAME}' 에이전트 목록 확인")

        # 수정(펜) 버튼 → 빌더 설정 검증
        my_agents_page.click_edit(self._AGENT_NAME)
        actual_name  = builder_page.get_name_value()
        actual_rules = builder_page.get_system_prompt_value()
        assert actual_name == self._AGENT_NAME, \
            f"[실패] 에이전트 이름 불일치. 입력: '{self._AGENT_NAME}', 실제: '{actual_name}'"
        assert actual_rules == self._AGENT_RULES, \
            f"[실패] 규칙 불일치. 입력: '{self._AGENT_RULES}', 실제: '{actual_rules}'"
        logger.info("[5/5] 수정하기 진입 후 이름·규칙 설정 일치 검증 완료")


@pytest.mark.smoke
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("에이전트")
@allure.story("에이전트 제작")
class TestAgentOrgCreation:
    """기관 내 공유 에이전트 생성 및 탐색 목록 노출 / 삭제 검증"""

    _AGENT_NAME  = "SA-007_기관공유에이전트"
    _AGENT_RULES = "SA-007_기관공유규칙"

    @allure.title("[SA-007] 기관 내 공유 에이전트 생성 후 에이전트 탐색 목록 노출 확인")
    def test_sa007_create_org_agent_and_verify_in_list(self, logged_in_driver, base_url):
        """
        [SA-007] 기관 내 공유로 에이전트 생성 후
        에이전트 탐색 페이지 목록에 노출되는지 검증한다.
        """
        search_agent_page = FindAgentPage(logged_in_driver, base_url)
        builder_page    = AgentBuilderPage(logged_in_driver, base_url)

        # 빌더 진입 및 폼 작성
        search_agent_page.open()
        search_agent_page.click_make_agent()
        builder_page.click_form_tab()
        builder_page.enter_name(self._AGENT_NAME)
        builder_page.enter_system_prompt(self._AGENT_RULES)
        assert builder_page.wait_for_create_button_enabled(), \
            "[실패] 이름·규칙 입력 후에도 만들기 버튼이 비활성화 상태입니다."
        logger.info("[1/5] 빌더 진입 및 이름·규칙 입력 완료")

        # 만들기 → 기관 내 공유 선택 후 저장
        builder_page.click_create()
        builder_page.select_organization_and_save()
        logger.info("[2/5] 만들기 클릭 → 기관 내 공유 저장 완료")

        # 뒤로가기 → 사이드바 재클릭으로 탐색 목록 새로고침 → 스크롤 후 에이전트 확인 (서버 반영 대기)
        builder_page.click_back()
        search_agent_page.open()  # 사이드바 버튼 재클릭으로 목록 갱신
        search_agent_page.scroll_to_bottom()
        assert search_agent_page.wait_until_agent_visible(self._AGENT_NAME), \
            f"[실패] '{self._AGENT_NAME}' 에이전트가 탐색 목록에 없습니다."
        logger.info(f"[3/5] '{self._AGENT_NAME}' 에이전트 탐색 목록 확인")

        # 에이전트 탐색 페이지에서 줄임 메뉴(···)로 삭제
        search_agent_page.delete_agent(self._AGENT_NAME)
        logger.info("[4/5] 에이전트 탐색 페이지에서 삭제 완료")

        # 삭제 후 에이전트 탐색 목록에서 사라짐 확인
        search_agent_page.open()
        search_agent_page.scroll_to_bottom()
        assert not search_agent_page.is_agent_visible(self._AGENT_NAME), \
            f"[실패] '{self._AGENT_NAME}' 에이전트가 삭제 후에도 탐색 목록에 남아있습니다."
        logger.info(f"[5/5] 에이전트 삭제 후 탐색 목록에서 사라짐 확인")


@allure.severity(allure.severity_level.MINOR)
@allure.feature("에이전트")
@allure.story("에이전트 제작")
class TestAgentDetailFields(_AgentCleanupBase):
    """한줄 소개·카테고리 저장 검증"""

    _AGENT_NAME   = "SA-008_상세필드에이전트"
    _AGENT_RULES  = "SA-008_테스트규칙"
    _DESCRIPTION  = "SA-008_한줄소개테스트"
    _PURPOSE      = "education"
    _PURPOSE_TEXT = "교육 지원"

    @allure.title("[SA-008] 한줄 소개·카테고리 입력 후 수정 화면에서 저장 검증")
    def test_sa008_description_and_purpose_saved(self, logged_in_driver, base_url):
        """
        [SA-008] 한줄 소개와 카테고리를 입력 후 에이전트 생성 시
        내 에이전트 카드에 한줄 소개가 표시되고, 수정 화면에서 입력값이 유지되어야 한다.
        """
        search_agent_page = FindAgentPage(logged_in_driver, base_url)
        builder_page    = AgentBuilderPage(logged_in_driver, base_url)
        my_agents_page  = MyAgentsPage(logged_in_driver, base_url)

        # 빌더 진입 및 필드 입력
        search_agent_page.open()
        search_agent_page.click_make_agent()
        builder_page.click_form_tab()
        builder_page.enter_name(self._AGENT_NAME)
        builder_page.enter_system_prompt(self._AGENT_RULES)
        builder_page.enter_description(self._DESCRIPTION)
        builder_page.select_purpose(self._PURPOSE)
        assert builder_page.wait_for_create_button_enabled(), \
            "[실패] 이름·규칙 입력 후에도 만들기 버튼이 비활성화 상태입니다."
        logger.info("[1/4] 빌더 진입 및 이름·규칙·한줄소개·카테고리 입력 완료")

        # 만들기 → 나만 보기 저장
        builder_page.click_create()
        builder_page.select_private_and_save()
        logger.info("[2/4] 만들기 클릭 → 나만 보기 저장 완료")

        # 내 에이전트 이동 → 카드에 한줄 소개 표시 확인
        builder_page.click_back()
        search_agent_page.click_my_agents()
        my_agents_page.scroll_to_bottom()
        card = my_agents_page.find_agent_card(self._AGENT_NAME)
        assert card is not None, \
            f"[실패] '{self._AGENT_NAME}' 에이전트가 목록에 없습니다."
        assert self._DESCRIPTION in card.text, \
            f"[실패] 카드에 한줄 소개 '{self._DESCRIPTION}'가 표시되지 않습니다. 카드 텍스트: '{card.text}'"
        logger.info(f"[3/4] 내 에이전트 카드에 한줄 소개 '{self._DESCRIPTION}' 표시 확인")

        # 수정(펜) → 한줄소개·카테고리 저장 검증
        my_agents_page.click_edit(self._AGENT_NAME)
        actual_desc    = builder_page.get_description_value()
        actual_purpose = builder_page.get_selected_purpose_text()
        assert actual_desc == self._DESCRIPTION, \
            f"[실패] 한줄 소개 불일치. 입력: '{self._DESCRIPTION}', 실제: '{actual_desc}'"
        assert self._PURPOSE_TEXT in actual_purpose, \
            f"[실패] 카테고리 불일치. 기대: '{self._PURPOSE_TEXT}', 실제: '{actual_purpose}'"
        logger.info(f"[4/4] 수정 화면에서 한줄 소개·카테고리 저장 검증 완료")


@allure.severity(allure.severity_level.MINOR)
@allure.feature("에이전트")
@allure.story("에이전트 제작")
class TestAgentConversationStarters(_AgentCleanupBase):
    """시작 대화 미리보기 패널 표시 검증"""

    _AGENT_NAME  = "SA-009_시작대화에이전트"
    _AGENT_RULES = "SA-009_테스트규칙"
    _STARTERS    = ["첫번째질문", "두번째질문", "세번째질문", "네번째질문"]

    @allure.title("[SA-009] 시작 대화 4개 입력 후 미리보기 패널 표시 검증")
    def test_sa009_conversation_starters_preview(self, logged_in_driver, base_url):
        """
        [SA-009] 시작 대화를 4개 입력 시 빌더 오른쪽 미리보기 패널에
        입력한 텍스트와 일치하는 버튼 4개가 표시되어야 한다.
        """
        search_agent_page = FindAgentPage(logged_in_driver, base_url)
        builder_page    = AgentBuilderPage(logged_in_driver, base_url)
        my_agents_page  = MyAgentsPage(logged_in_driver, base_url)

        # 빌더 진입 및 기본 필드 입력
        search_agent_page.open()
        search_agent_page.click_make_agent()
        builder_page.click_form_tab()
        builder_page.enter_name(self._AGENT_NAME)
        builder_page.enter_system_prompt(self._AGENT_RULES)
        logger.info("[1/4] 빌더 진입 및 이름·규칙 입력 완료")

        # 시작 대화 4개 입력 → 미리보기 패널 확인
        for i, starter in enumerate(self._STARTERS):
            builder_page.enter_starter(i, starter)
        preview_texts = builder_page.get_preview_starter_texts()
        assert len(preview_texts) == len(self._STARTERS), \
            f"[실패] 미리보기 시작 대화 버튼 수 불일치. 기대: {len(self._STARTERS)}, 실제: {len(preview_texts)}"
        for starter in self._STARTERS:
            assert starter in preview_texts, \
                f"[실패] 미리보기에 '{starter}' 버튼이 표시되지 않습니다. 실제 목록: {preview_texts}"
        logger.info(f"[2/4] 미리보기 패널에 시작 대화 {len(preview_texts)}개 표시 확인: {preview_texts}")

        # 만들기 → 나만 보기 저장
        assert builder_page.wait_for_create_button_enabled(), \
            "[실패] 이름·규칙 입력 후에도 만들기 버튼이 비활성화 상태입니다."
        builder_page.click_create()
        builder_page.select_private_and_save()
        logger.info("[3/4] 만들기 클릭 → 나만 보기 저장 완료")

        # 내 에이전트 이동 → 에이전트 목록 확인
        builder_page.click_back()
        search_agent_page.click_my_agents()
        my_agents_page.scroll_to_bottom()
        assert my_agents_page.is_agent_visible(self._AGENT_NAME), \
            f"[실패] '{self._AGENT_NAME}' 에이전트가 내 에이전트 목록에 없습니다."
        logger.info(f"[4/4] 내 에이전트 목록에서 '{self._AGENT_NAME}' 확인")


@allure.severity(allure.severity_level.MINOR)
@allure.feature("에이전트")
@allure.story("에이전트 제작")
class TestAgentFeatureCheckboxes(_AgentCleanupBase):
    """기능 체크박스 선택 저장 검증"""

    _AGENT_NAME  = "SA-010_기능체크에이전트"
    _AGENT_RULES = "SA-010_테스트규칙"
    _CHECKED     = ["web_search", "image_generation"]
    _UNCHECKED   = ["web_browsing", "code_execution"]

    @allure.title("[SA-010] 기능 체크박스 선택 후 수정 화면에서 저장 검증")
    def test_sa010_feature_checkboxes_saved(self, logged_in_driver, base_url):
        """
        [SA-010] 웹 검색·이미지 생성 체크박스 선택 후 에이전트 생성 시
        수정 화면에서 선택한 항목은 체크, 선택하지 않은 항목은 미체크 상태여야 한다.
        """
        search_agent_page = FindAgentPage(logged_in_driver, base_url)
        builder_page    = AgentBuilderPage(logged_in_driver, base_url)
        my_agents_page  = MyAgentsPage(logged_in_driver, base_url)

        # 빌더 진입 및 기본 필드 입력
        search_agent_page.open()
        search_agent_page.click_make_agent()
        builder_page.click_form_tab()
        builder_page.enter_name(self._AGENT_NAME)
        builder_page.enter_system_prompt(self._AGENT_RULES)
        logger.info("[1/4] 빌더 진입 및 이름·규칙 입력 완료")

        # 웹 검색·이미지 생성 체크박스 선택
        for value in self._CHECKED:
            builder_page.click_checkbox(value)
        logger.info(f"[2/4] 체크박스 선택 완료: {self._CHECKED}")

        # 만들기 → 나만 보기 저장
        assert builder_page.wait_for_create_button_enabled(), \
            "[실패] 이름·규칙 입력 후에도 만들기 버튼이 비활성화 상태입니다."
        builder_page.click_create()
        builder_page.select_private_and_save()
        logger.info("[3/4] 만들기 클릭 → 나만 보기 저장 완료")

        # 내 에이전트 이동 → 수정(펜) → 체크박스 상태 검증
        builder_page.click_back()
        search_agent_page.click_my_agents()
        my_agents_page.scroll_to_bottom()
        my_agents_page.click_edit(self._AGENT_NAME)

        for value in self._CHECKED:
            assert builder_page.is_checkbox_checked(value), \
                f"[실패] '{value}' 체크박스가 체크 상태가 아닙니다."
        for value in self._UNCHECKED:
            assert not builder_page.is_checkbox_checked(value), \
                f"[실패] '{value}' 체크박스가 미체크 상태가 아닙니다."
        logger.info(f"[4/4] 수정 화면에서 체크박스 상태 검증 완료 — 체크: {self._CHECKED}, 미체크: {self._UNCHECKED}")


@allure.severity(allure.severity_level.TRIVIAL)
@allure.feature("에이전트")
@allure.story("에이전트 제작")
class TestAgentPhotoUpload(_AgentCleanupBase):
    """프로필 사진 업로드 검증"""

    _AGENT_NAME  = "SA-011_사진업로드에이전트"
    _AGENT_RULES = "SA-011_테스트규칙"

    @allure.title("[SA-011] 프로필 사진 업로드 후 아바타 반영 확인")
    def test_sa011_photo_upload(self, logged_in_driver, base_url):
        """
        [SA-011] 에이전트 빌더에서 프로필 사진 업로드 시
        아바타 영역에 업로드한 이미지가 반영되어야 한다.
        """
        search_agent_page = FindAgentPage(logged_in_driver, base_url)
        builder_page    = AgentBuilderPage(logged_in_driver, base_url)
        my_agents_page  = MyAgentsPage(logged_in_driver, base_url)

        # 빌더 진입 및 기본 필드 입력
        search_agent_page.open()
        search_agent_page.click_make_agent()
        builder_page.click_form_tab()
        builder_page.enter_name(self._AGENT_NAME)
        builder_page.enter_system_prompt(self._AGENT_RULES)
        logger.info("[1/4] 빌더 진입 및 이름·규칙 입력 완료")

        # 사진 업로드
        builder_page.upload_photo(IMAGE_FILE)
        logger.info("[2/4] 사진 업로드 완료")

        # 만들기 → 나만 보기 저장
        assert builder_page.wait_for_create_button_enabled(), \
            "[실패] 이름·규칙 입력 후에도 만들기 버튼이 비활성화 상태입니다."
        builder_page.click_create()
        builder_page.select_private_and_save()
        logger.info("[3/4] 만들기 클릭 → 나만 보기 저장 완료")

        # 내 에이전트 이동 → 수정 탭 진입 → 아바타 이미지 반영 확인
        builder_page.click_back()
        search_agent_page.click_my_agents()
        my_agents_page.scroll_to_bottom()
        my_agents_page.click_edit(self._AGENT_NAME)
        assert builder_page.is_photo_uploaded(), \
            "[실패] 수정 탭에서 아바타에 업로드한 이미지가 표시되지 않습니다."
        logger.info("[4/4] 수정 탭에서 아바타 이미지 저장 확인")


@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("에이전트")
@allure.story("에이전트 제작")
class TestAgentKnowledgeUpload(_AgentCleanupBase):
    """지식 파일 업로드 검증"""

    _AGENT_NAME  = "SA-012_지식파일에이전트"
    _AGENT_RULES = "SA-012_테스트규칙"

    @allure.title("[SA-012] 지식 파일 업로드 후 수정 화면에서 반영 확인")
    def test_sa012_knowledge_file_upload(self, logged_in_driver, base_url):
        """
        [SA-012] 에이전트 빌더에서 지식 파일 업로드 시
        수정 화면에서 성공 아이콘과 파일명이 표시되어야 한다.
        """
        search_agent_page = FindAgentPage(logged_in_driver, base_url)
        builder_page    = AgentBuilderPage(logged_in_driver, base_url)
        my_agents_page  = MyAgentsPage(logged_in_driver, base_url)

        # 빌더 진입 및 기본 필드 입력
        search_agent_page.open()
        search_agent_page.click_make_agent()
        builder_page.click_form_tab()
        builder_page.enter_name(self._AGENT_NAME)
        builder_page.enter_system_prompt(self._AGENT_RULES)
        logger.info("[1/4] 빌더 진입 및 이름·규칙 입력 완료")

        # 지식 파일 업로드
        builder_page.upload_knowledge_file(KNOWLEDGE_FILE)
        logger.info("[2/4] 지식 파일 업로드 완료")

        # 만들기 → 나만 보기 저장
        assert builder_page.wait_for_create_button_enabled(), \
            "[실패] 이름·규칙 입력 후에도 만들기 버튼이 비활성화 상태입니다."
        builder_page.click_create()
        builder_page.select_private_and_save()
        logger.info("[3/4] 만들기 클릭 → 나만 보기 저장 완료")

        # 내 에이전트 이동 → 수정 탭 진입 → 지식 파일 반영 확인
        builder_page.click_back()
        search_agent_page.click_my_agents()
        my_agents_page.scroll_to_bottom()
        my_agents_page.click_edit(self._AGENT_NAME)
        assert builder_page.is_knowledge_file_uploaded(KNOWLEDGE_FILE.name), \
            f"[실패] 수정 탭에서 지식 파일 '{KNOWLEDGE_FILE.name}'이 표시되지 않습니다."
        logger.info(f"[4/4] 수정 탭에서 지식 파일 '{KNOWLEDGE_FILE.name}' 및 성공 아이콘 확인")


@pytest.mark.smoke
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("에이전트")
@allure.story("에이전트 수정")
class TestAgentEdit:
    """에이전트 전체 필드 수정 및 반영 검증"""

    _INIT_NAME        = "SA-013_수정테스트에이전트"
    _MOD_NAME         = "SA-013_수정테스트에이전트(수정됨)"
    _INIT_DESC        = "SA-013_수정테스트"
    _MOD_DESC         = "SA-013_수정테스트(수정됨)"
    _INIT_PURPOSE     = "other"
    _MOD_PURPOSE      = "programming"
    _MOD_PURPOSE_TEXT = "프로그래밍"
    _INIT_RULES       = "SA-013_수정테스트규칙"
    _MOD_RULES        = "SA-013_수정테스트규칙(수정됨)"
    _INIT_STARTER     = "시작 대화 창"
    _MOD_STARTER      = "시작 대화 창(수정됨)"
    _INIT_CHECKED     = ["web_search", "image_generation"]
    _MOD_CHECKED      = ["web_browsing", "code_execution"]
    _INIT_PHOTO       = IMAGE_FILE
    _MOD_PHOTO        = MOD_FILE
    _INIT_KNOWLEDGE   = PDF_FILE
    _MOD_KNOWLEDGE    = XLSX_FILE

    @pytest.fixture(autouse=True)
    def cleanup(self, logged_in_driver, base_url):
        yield
        search_agent_page = FindAgentPage(logged_in_driver, base_url)
        my_agents_page = MyAgentsPage(logged_in_driver, base_url)
        search_agent_page.open()
        search_agent_page.click_my_agents()
        if my_agents_page.is_agent_visible(self._MOD_NAME):
            my_agents_page.delete_agent(self._MOD_NAME)

    @allure.title("[SA-013] 에이전트 전체 필드 수정 후 반영 검증")
    def test_sa013_edit_agent(self, logged_in_driver, base_url):
        """
        [SA-013] 에이전트 전체 필드(이름·소개·카테고리·규칙·시작대화·지식·기능·사진) 수정 후
        업데이트 시 수정 화면에서 모든 변경 사항이 반영되어야 한다.
        """
        search_agent_page = FindAgentPage(logged_in_driver, base_url)
        builder_page    = AgentBuilderPage(logged_in_driver, base_url)
        my_agents_page  = MyAgentsPage(logged_in_driver, base_url)

        # 초기 에이전트 생성
        search_agent_page.open()
        search_agent_page.click_make_agent()
        builder_page.click_form_tab()
        builder_page.enter_name(self._INIT_NAME)
        builder_page.enter_system_prompt(self._INIT_RULES)
        builder_page.enter_description(self._INIT_DESC)
        builder_page.select_purpose(self._INIT_PURPOSE)
        builder_page.enter_starter(0, self._INIT_STARTER)
        builder_page.upload_knowledge_file(self._INIT_KNOWLEDGE)
        for value in self._INIT_CHECKED:
            builder_page.click_checkbox(value)
        builder_page.upload_photo(self._INIT_PHOTO)
        assert builder_page.wait_for_create_button_enabled(), \
            "[실패] 이름·규칙 입력 후에도 만들기 버튼이 비활성화 상태입니다."
        builder_page.click_create()
        builder_page.select_private_and_save()
        logger.info("[1/4] 초기 에이전트 생성 완료")

        # 내 에이전트 → 수정 버튼 클릭 → 전체 필드 수정
        builder_page.click_back()
        search_agent_page.click_my_agents()
        my_agents_page.scroll_to_bottom()
        my_agents_page.click_edit(self._INIT_NAME)
        builder_page.enter_name(self._MOD_NAME)
        builder_page.enter_description(self._MOD_DESC)
        builder_page.select_purpose(self._MOD_PURPOSE)
        builder_page.enter_system_prompt(self._MOD_RULES)
        builder_page.enter_starter(0, self._MOD_STARTER)
        builder_page.delete_knowledge_file(self._INIT_KNOWLEDGE.name)
        builder_page.upload_knowledge_file(self._MOD_KNOWLEDGE, check_success=False)
        for value in self._INIT_CHECKED:
            builder_page.click_checkbox(value)  # 체크 해제
        for value in self._MOD_CHECKED:
            builder_page.click_checkbox(value)  # 체크
        builder_page.upload_photo(self._MOD_PHOTO)
        logger.info("[2/4] 전체 필드 수정 완료")

        # 업데이트 버튼 클릭 → 저장
        builder_page.click_create()
        builder_page.select_private_and_save()
        logger.info("[3/4] 업데이트 클릭 → 저장 완료")

        # 내 에이전트 → 수정 탭 재진입 → 변경 사항 검증
        builder_page.click_back()
        search_agent_page.open()
        search_agent_page.click_my_agents()
        my_agents_page.click_edit(self._MOD_NAME)

        actual_name    = builder_page.get_name_value()
        actual_desc    = builder_page.get_description_value()
        actual_purpose = builder_page.get_selected_purpose_text()
        actual_rules   = builder_page.get_system_prompt_value()
        actual_starter = builder_page.get_starter_value(0)
        assert actual_name == self._MOD_NAME, \
            f"[실패] 이름 불일치. 기대: '{self._MOD_NAME}', 실제: '{actual_name}'"
        assert actual_desc == self._MOD_DESC, \
            f"[실패] 한줄 소개 불일치. 기대: '{self._MOD_DESC}', 실제: '{actual_desc}'"
        assert self._MOD_PURPOSE_TEXT in actual_purpose, \
            f"[실패] 카테고리 불일치. 기대: '{self._MOD_PURPOSE_TEXT}', 실제: '{actual_purpose}'"
        assert actual_rules == self._MOD_RULES, \
            f"[실패] 규칙 불일치. 기대: '{self._MOD_RULES}', 실제: '{actual_rules}'"
        assert actual_starter == self._MOD_STARTER, \
            f"[실패] 시작 대화 불일치. 기대: '{self._MOD_STARTER}', 실제: '{actual_starter}'"
        assert builder_page.is_knowledge_file_uploaded(self._MOD_KNOWLEDGE.name), \
            f"[실패] 수정 탭에서 지식 파일 '{self._MOD_KNOWLEDGE.name}'이 표시되지 않습니다."
        for value in self._MOD_CHECKED:
            assert builder_page.is_checkbox_checked(value), \
                f"[실패] '{value}' 체크박스가 체크 상태가 아닙니다."
        for value in self._INIT_CHECKED:
            assert not builder_page.is_checkbox_checked(value), \
                f"[실패] '{value}' 체크박스가 미체크 상태가 아닙니다."
        assert builder_page.is_photo_uploaded(), \
            "[실패] 수정 탭에서 프로필 사진이 표시되지 않습니다."
        logger.info("[4/4] 수정 사항 반영 검증 완료")


@pytest.mark.smoke
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("에이전트")
@allure.story("에이전트 삭제")
class TestAgentDelete:
    """내 에이전트 페이지에서 에이전트 삭제 검증"""

    _AGENT_NAME  = "SA-014_삭제테스트에이전트"
    _AGENT_RULES = "SA-014_테스트규칙"

    @allure.title("[SA-014] 내 에이전트 페이지에서 삭제 버튼으로 에이전트 삭제 확인")
    def test_sa014_delete_agent_from_my_agents(self, logged_in_driver, base_url):
        """
        [SA-014] 내 에이전트 페이지에서 삭제(휴지통) 버튼 클릭 후
        확인 다이얼로그에서 '삭제' 클릭 시 에이전트가 목록에서 사라져야 한다.
        """
        search_agent_page = FindAgentPage(logged_in_driver, base_url)
        builder_page    = AgentBuilderPage(logged_in_driver, base_url)
        my_agents_page  = MyAgentsPage(logged_in_driver, base_url)

        # 테스트용 에이전트 생성
        search_agent_page.open()
        search_agent_page.click_make_agent()
        builder_page.click_form_tab()
        builder_page.enter_name(self._AGENT_NAME)
        builder_page.enter_system_prompt(self._AGENT_RULES)
        assert builder_page.wait_for_create_button_enabled(), \
            "[실패] 이름·규칙 입력 후에도 만들기 버튼이 비활성화 상태입니다."
        builder_page.click_create()
        builder_page.select_private_and_save()
        logger.info("[1/3] 테스트용 에이전트 생성 완료")

        # 내 에이전트 이동 → 목록 확인
        builder_page.click_back()
        search_agent_page.click_my_agents()
        my_agents_page.scroll_to_bottom()
        assert my_agents_page.is_agent_visible(self._AGENT_NAME), \
            f"[실패] '{self._AGENT_NAME}' 에이전트가 내 에이전트 목록에 없습니다."
        logger.info("[2/3] 내 에이전트 목록에서 생성된 에이전트 확인")

        # 삭제 버튼 클릭 → 확인 다이얼로그 → 삭제 완료 → 목록에서 사라짐 확인
        my_agents_page.click_delete(self._AGENT_NAME)
        my_agents_page.confirm_delete()
        assert not my_agents_page.is_agent_visible(self._AGENT_NAME), \
            f"[실패] '{self._AGENT_NAME}' 에이전트가 삭제 후에도 목록에 남아있습니다."
        logger.info("[3/3] 삭제 후 목록에서 사라짐 확인")


@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("에이전트")
@allure.story("에이전트 탐색")
class TestAgentFilter:
    """에이전트 탐색 페이지 카테고리 필터 검증"""

    _AGENTS = [
        {"name": "SA-015_교육지원에이전트", "rules": "SA-015_교육지원규칙", "purpose": "education",  "filter": "교육 지원"},
        {"name": "SA-015_콘텐츠에이전트",   "rules": "SA-015_콘텐츠규칙",   "purpose": "contents",  "filter": "글쓰기 · 콘텐츠 제작"},
        {"name": "SA-015_내부지원에이전트", "rules": "SA-015_내부지원규칙", "purpose": "operation", "filter": "내부 지원 · 안내"},
        {"name": "SA-015_기타에이전트",     "rules": "SA-015_기타규칙",     "purpose": "other",     "filter": "기타"},
    ]

    @pytest.fixture(autouse=True)
    def cleanup(self, logged_in_driver, base_url):
        yield
        search_agent_page = FindAgentPage(logged_in_driver, base_url)
        my_agents_page = MyAgentsPage(logged_in_driver, base_url)
        search_agent_page.open()
        search_agent_page.click_my_agents()
        for agent in self._AGENTS:
            if my_agents_page.is_agent_visible(agent["name"]):
                my_agents_page.delete_agent(agent["name"])

    @allure.title("[SA-015] 카테고리 필터 클릭 시 해당 카테고리 에이전트 표시 확인")
    def test_sa015_filter_by_category(self, logged_in_driver, base_url):
        """
        [SA-015] 에이전트 탐색 페이지에서 카테고리 필터 클릭 시
        해당 카테고리로 생성된 에이전트가 목록에 표시되어야 한다.
        """
        search_agent_page = FindAgentPage(logged_in_driver, base_url)
        builder_page = AgentBuilderPage(logged_in_driver, base_url)

        # 카테고리별 에이전트 4개 생성 (기관 내 공유)
        for i, agent in enumerate(self._AGENTS):
            search_agent_page.open()
            search_agent_page.click_make_agent()
            builder_page.click_form_tab()
            builder_page.enter_name(agent["name"])
            builder_page.enter_system_prompt(agent["rules"])
            builder_page.select_purpose(agent["purpose"])
            assert builder_page.wait_for_create_button_enabled(), \
                f"[실패] '{agent['name']}' 이름·규칙 입력 후에도 만들기 버튼이 비활성화 상태입니다."
            builder_page.click_create()
            builder_page.select_organization_and_save()
            builder_page.click_back()
            logger.info(f"[1/2] ({i+1}/{len(self._AGENTS)}) '{agent['name']}' 기관 공유 에이전트 생성 완료")

        # 에이전트 탐색 페이지 이동 (목록 갱신)
        search_agent_page.open()
        logger.info("[이동] 에이전트 탐색 페이지 진입")

        # '전체' 필터: 생성한 4개 에이전트 모두 노출 확인
        search_agent_page.click_filter("전체")
        for agent in self._AGENTS:
            assert search_agent_page.wait_until_agent_visible(agent["name"]), \
                f"[실패] '전체' 필터에서 '{agent['name']}' 에이전트가 표시되지 않습니다."
            search_agent_page.scroll_to_top()
        logger.info(f"[1/2] '전체' 필터 → 생성한 {len(self._AGENTS)}개 에이전트 모두 확인")

        # 카테고리 필터별 에이전트 노출 검증
        for i, agent in enumerate(self._AGENTS):
            search_agent_page.click_filter(agent["filter"])
            assert search_agent_page.wait_until_agent_visible(agent["name"]), \
                f"[실패] '{agent['filter']}' 필터 적용 후 '{agent['name']}' 에이전트가 표시되지 않습니다."
            search_agent_page.scroll_to_top()
            logger.info(f"[2/2] ({i+1}/{len(self._AGENTS)}) '{agent['filter']}' 필터 → '{agent['name']}' 확인")


@pytest.mark.smoke
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("에이전트")
@allure.story("에이전트 탐색")
class TestAgentSearch(_AgentCleanupBase):
    """에이전트 탐색 검색 기능 검증"""

    _AGENT_NAME      = "SA-016_검색테스트에이전트"
    _AGENT_RULES     = "SA-016_검색테스트규칙"
    _NO_RESULT_QUERY = "교사 지도 상담"

    @allure.title("[SA-016] 에이전트 탐색 페이지 검색 기능 검증")
    def test_sa016_search_agent(self, logged_in_driver, base_url):
        """
        [SA-016] 에이전트명 검색 시 해당 에이전트가 표시되고, 존재하지 않는 검색어 입력 시
        목록이 사라지며, 검색어 초기화 후 전체 목록이 복원되어야 한다.
        """
        search_agent_page = FindAgentPage(logged_in_driver, base_url)
        builder_page      = AgentBuilderPage(logged_in_driver, base_url)

        # 테스트용 에이전트 생성 (기관 내 공유)
        search_agent_page.open()
        search_agent_page.click_make_agent()
        builder_page.click_form_tab()
        builder_page.enter_name(self._AGENT_NAME)
        builder_page.enter_system_prompt(self._AGENT_RULES)
        assert builder_page.wait_for_create_button_enabled(), \
            "[실패] 이름·규칙 입력 후에도 만들기 버튼이 비활성화 상태입니다."
        builder_page.click_create()
        builder_page.select_organization_and_save()
        builder_page.click_back()
        logger.info("[1/4] 테스트용 에이전트 생성 완료 (기관 내 공유)")

        # 에이전트 탐색 페이지 이동
        search_agent_page.open()
        logger.info("[이동] 에이전트 탐색 페이지 진입")

        # 에이전트명 검색 → 목록 노출 확인 (debounce는 wait_until_agent_visible 폴링으로 흡수)
        search_agent_page.search(self._AGENT_NAME)
        assert search_agent_page.wait_until_agent_visible(self._AGENT_NAME), \
            f"[실패] '{self._AGENT_NAME}' 검색 결과에 에이전트가 표시되지 않습니다."
        logger.info(f"[2/4] '{self._AGENT_NAME}' 검색 → 에이전트 목록 노출 확인")

        # 존재하지 않는 검색어 → 목록 미노출 확인 (debounce는 invisibility 폴링으로 흡수)
        search_agent_page.search(self._NO_RESULT_QUERY)
        assert search_agent_page.wait_for_no_results(), \
            f"[실패] '{self._NO_RESULT_QUERY}' 검색 후 에이전트 목록이 표시됩니다."
        logger.info(f"[3/4] '{self._NO_RESULT_QUERY}' 검색 → 에이전트 목록 미노출 확인")

        # 검색어 초기화 → 전체 목록 복원 확인
        search_agent_page.search("")
        assert search_agent_page.wait_until_agent_visible(self._AGENT_NAME), \
            f"[실패] 검색어 초기화 후 '{self._AGENT_NAME}'이 목록에서 복원되지 않습니다."
        logger.info(f"[4/4] 검색어 초기화 후 '{self._AGENT_NAME}' 목록 복원 확인")


@allure.severity(allure.severity_level.MINOR)
@allure.feature("에이전트")
@allure.story("에이전트 제작")
class TestAgentBuilderEdgeCases:
    """에이전트 제작 페이지 이름·규칙 입력 엣지 케이스 검증"""

    _NAME_OVER_LIMIT  = "A" * 101
    _RULES_OVER_LIMIT = "A" * 5001

    @allure.title("[SA-017] 이름·규칙 최대 글자 초과 및 공백 입력 시 만들기 버튼 비활성화 확인")
    def test_sa017_name_and_rules_edge_cases(self, logged_in_driver, base_url):
        """
        [SA-017] 이름 101자·규칙 5001자 초과 입력 및 공백만 입력 시
        만들기 버튼이 비활성화 상태여야 한다.
        """
        search_agent_page = FindAgentPage(logged_in_driver, base_url)
        builder_page      = AgentBuilderPage(logged_in_driver, base_url)

        # 빌더 진입
        search_agent_page.open()
        search_agent_page.click_make_agent()
        builder_page.click_form_tab()
        logger.info("[1/6] 에이전트 빌더 진입 완료")

        # 규칙 정상 입력 + 이름 101자 입력 → 만들기 버튼 비활성화 확인
        builder_page.enter_system_prompt("테스트")
        builder_page.enter_name(self._NAME_OVER_LIMIT)
        assert not builder_page.is_create_button_enabled(), \
            "[실패] 이름 101자 입력 시 만들기 버튼이 활성화되어 있습니다."
        logger.info("[2/6] 이름 101자 입력 → 만들기 버튼 비활성화 확인")

        # 이름 칸 비우고 스페이스 한 칸 입력 → 만들기 버튼 비활성화 확인
        builder_page.clear_name()
        builder_page.enter_name(" ")
        assert not builder_page.is_create_button_enabled(), \
            "[실패] 이름에 공백만 입력 시 만들기 버튼이 활성화되어 있습니다."
        logger.info("[3/6] 이름 공백 입력 → 만들기 버튼 비활성화 확인")

        # 이름에 정상값 입력 후 규칙 칸 비우고 5001자 입력 → 만들기 버튼 비활성화 확인
        builder_page.clear_name()
        builder_page.enter_name("테스트")
        logger.info("[4/6] 이름 정상값 입력 완료")
        builder_page.clear_system_prompt()
        builder_page.enter_system_prompt(self._RULES_OVER_LIMIT)
        assert not builder_page.is_create_button_enabled(), \
            "[실패] 규칙 5001자 입력 시 만들기 버튼이 활성화되어 있습니다."
        logger.info("[5/6] 규칙 5001자 입력 → 만들기 버튼 비활성화 확인")

        # 규칙 칸 비우고 스페이스 한 칸 입력 → 만들기 버튼 비활성화 확인
        builder_page.clear_system_prompt()
        builder_page.enter_system_prompt(" ")
        assert not builder_page.is_create_button_enabled(), \
            "[실패] 규칙에 공백만 입력 시 만들기 버튼이 활성화되어 있습니다."
        logger.info("[6/6] 규칙 공백 입력 → 만들기 버튼 비활성화 확인")


@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("에이전트")
@allure.story("에이전트 수정")
class TestAgentScopeChange(_AgentCleanupBase):
    """공개 범위 변경 (나만 보기 → 기관 내 공유) 검증"""

    _AGENT_NAME  = "SA-018_범위변경에이전트"
    _AGENT_RULES = "SA-018_범위변경규칙"

    @allure.title("[SA-018] 나만 보기 에이전트를 기관 내 공유로 변경 후 탐색 목록 노출 확인")
    def test_sa018_change_scope_to_org(self, logged_in_driver, base_url):
        """
        [SA-018] 나만 보기로 생성한 에이전트의 공개 범위를 기관 내 공유로 수정하면
        에이전트 탐색 목록에 노출되어야 한다.
        """
        search_agent_page = FindAgentPage(logged_in_driver, base_url)
        builder_page      = AgentBuilderPage(logged_in_driver, base_url)
        my_agents_page    = MyAgentsPage(logged_in_driver, base_url)

        # 나만 보기로 에이전트 생성
        search_agent_page.open()
        search_agent_page.click_make_agent()
        builder_page.click_form_tab()
        builder_page.enter_name(self._AGENT_NAME)
        builder_page.enter_system_prompt(self._AGENT_RULES)
        assert builder_page.wait_for_create_button_enabled(), \
            "[실패] 이름·규칙 입력 후에도 만들기 버튼이 비활성화 상태입니다."
        builder_page.click_create()
        builder_page.select_private_and_save()
        builder_page.click_back()
        logger.info("[1/3] 나만 보기 에이전트 생성 완료")

        # 내 에이전트 → 수정 진입 → 한줄 소개 입력으로 폼 dirty 처리 → 기관 내 공유로 변경
        search_agent_page.click_my_agents()
        my_agents_page.scroll_to_bottom()
        my_agents_page.click_edit(self._AGENT_NAME)
        builder_page.enter_description("SA-018_범위변경테스트")
        assert builder_page.wait_for_create_button_enabled(), \
            "[실패] 수정 후에도 업데이트 버튼이 비활성화 상태입니다."
        builder_page.click_create()
        builder_page.select_organization_and_save()
        builder_page.click_back()
        logger.info("[2/3] 공개 범위 → 기관 내 공유로 변경 완료")

        # 탐색 목록에 노출 확인
        search_agent_page.open()
        assert search_agent_page.wait_until_agent_visible(self._AGENT_NAME), \
            f"[실패] 기관 내 공유로 변경 후 '{self._AGENT_NAME}'이 탐색 목록에 노출되지 않습니다."
        logger.info(f"[3/3] 기관 내 공유 변경 후 탐색 목록 노출 확인")


@pytest.mark.smoke
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("에이전트")
@allure.story("에이전트 탐색")
class TestAgentCardNavigation:
    """에이전트 탐색 카드 클릭 → 에이전트 페이지 진입 확인"""

    @allure.title("[SA-019] 에이전트 탐색 목록에서 카드 클릭 시 에이전트 페이지 진입 확인")
    def test_sa019_click_agent_card_navigates(self, logged_in_driver, base_url):
        """
        [SA-019] 에이전트 탐색 목록에서 에이전트 카드를 클릭하면
        해당 에이전트의 채팅·상세 페이지로 이동되어야 한다.
        """
        search_agent_page = FindAgentPage(logged_in_driver, base_url)

        # 탐색 페이지 진입 및 카드 로드 확인
        search_agent_page.open()
        assert search_agent_page.has_agent_cards(), \
            "[실패] 탐색 목록에 에이전트 카드가 없습니다."
        explore_url = logged_in_driver.current_url
        logger.info(f"[1/2] 탐색 페이지 진입 및 카드 로드 확인. URL: {explore_url}")

        # 첫 번째 카드 클릭 → 에이전트 페이지 이동 확인
        assert search_agent_page.click_agent_card(), \
            "[실패] 에이전트 카드를 찾을 수 없습니다."
        current_url = logged_in_driver.current_url
        assert current_url != explore_url, \
            "[실패] 에이전트 카드 클릭 후 페이지 이동이 되지 않았습니다."
        assert "/builder" not in current_url and "/mine" not in current_url, \
            f"[실패] 에이전트 카드 클릭 후 예상하지 않은 페이지로 이동했습니다. 현재 URL: {current_url}"
        logger.info(f"[2/2] 카드 클릭 후 에이전트 페이지 진입 확인. URL: {current_url}")
