# -*- coding: utf-8 -*-
"""
에이전트 탐색 기능에 대한 UI 시나리오 테스트 스크립트.
FA-001 ~
"""

import allure
import logging
from pages.find_agent_page import FindAgentPage, AgentBuilderPage

logger = logging.getLogger(__name__)


@allure.feature("에이전트")
@allure.story("에이전트 탐색")
class TestFindAgentPageLoad:
    """에이전트 탐색 페이지 로드 검증"""

    @allure.title("[FA-001] 에이전트 탐색 페이지 정상 로드 확인")
    def test_fa001_page_loaded(self, logged_in_driver, base_url):
        """
        [FA-001] 사이드바에서 '에이전트 탐색' 클릭 시
        에이전트 탐색 페이지가 정상적으로 로드되어야 한다.
        """
        find_agent_page = FindAgentPage(logged_in_driver, base_url)

        find_agent_page.open()

        assert find_agent_page.is_page_loaded(), \
            "[실패] 에이전트 탐색 페이지 타이틀이 표시되지 않습니다."

        current_url = logged_in_driver.current_url
        assert "/ai-helpy-chat/agents" in current_url, \
            f"[실패] 에이전트 탐색 페이지 URL이 올바르지 않습니다. 현재 URL: {current_url}"

        assert find_agent_page.is_search_input_visible(), \
            "[실패] 에이전트 검색 입력창이 표시되지 않습니다."

        assert find_agent_page.has_agent_cards(), \
            "[실패] 에이전트 카드 목록이 표시되지 않습니다."

        logger.info(f"에이전트 탐색 페이지 정상 로드 확인. URL: {current_url}")


@allure.feature("에이전트")
@allure.story("에이전트 만들기 네비게이션")
class TestFindAgentBuilderNavigation:
    """에이전트 만들기 페이지 이동 및 뒤로가기 검증"""

    @allure.title("[FA-002] 만들기 버튼 클릭 후 뒤로가기 시 에이전트 탐색 페이지 복귀 확인")
    def test_fa002_builder_navigation_and_back(self, logged_in_driver, base_url):
        """
        [FA-002] 에이전트 탐색 페이지에서 '만들기' 버튼 클릭 시 빌더 페이지로 이동되고,
        뒤로가기 버튼 클릭 시 에이전트 탐색 페이지로 정상 복귀되어야 한다.
        """
        find_agent_page = FindAgentPage(logged_in_driver, base_url)
        builder_page = AgentBuilderPage(logged_in_driver, base_url)

        find_agent_page.open()
        find_agent_page.click_make_agent()

        builder_url = logged_in_driver.current_url
        assert "/ai-helpy-chat/agents/" in builder_url and "/builder" in builder_url, \
            f"[실패] 에이전트 빌더 페이지로 이동되지 않았습니다. 현재 URL: {builder_url}"

        builder_page.click_back()

        assert find_agent_page.is_page_loaded(), \
            "[실패] 뒤로가기 후 에이전트 탐색 페이지로 복귀되지 않았습니다."

        current_url = logged_in_driver.current_url
        assert "/builder" not in current_url, \
            f"[실패] 에이전트 탐색 페이지 URL이 아닙니다. 현재 URL: {current_url}"

        logger.info(f"빌더 이동({builder_url}) → 뒤로가기 → 탐색 페이지 복귀({current_url}) 확인")
