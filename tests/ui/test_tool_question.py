"""
AI 도구 (퀴즈 생성) 기능에 대한 UI 시나리오 테스트 스크립트.
"""

import pytest
import allure
import logging
from pages.tool_page import ToolPage

logger = logging.getLogger(__name__)


@allure.feature("도구 기능")
@allure.story("퀴즈 생성 도구")
class TestToolQuestion:
    """AI 퀴즈 생성 도구 검증 테스트 스위트"""

    @allure.title("[TQ-001] 퀴즈 생성 페이지 브레드크럼 '도구 목록' 클릭 이동 테스트")
    def test_tq001_breadcrumb_to_tools_list(self, logged_in_driver, base_url):
        """
        [TQ-001] 퀴즈 생성 페이지에서 좌상단 브레드크럼의 '도구 목록'을 클릭하면
        도구 목록 페이지로 정상 이동되어야 한다.

        사전 조건:
        - 사용자가 로그인된 상태여야 한다.
        - 퀴즈 생성 페이지에 접근 가능한 상태여야 한다.
        """
        tool_page = ToolPage(logged_in_driver, base_url)

        # 1. 퀴즈 생성 페이지 직접 접속
        tool_page.open_quiz_tool()

        # 2. 브레드크럼 '도구 목록' 클릭
        tool_page.click_breadcrumb_tools()

        # 3. 도구 목록 페이지로 정상 이동되었는지 검증
        is_loaded = tool_page.is_tools_page_loaded()
        assert is_loaded is True, "브레드크럼 클릭 후 도구 목록 페이지로 이동되지 않았습니다."

        current_url = logged_in_driver.current_url
        assert tool_page.QUIZ_TOOL_ID not in current_url, \
            f"퀴즈 도구 페이지에서 벗어나지 못했습니다. 현재 URL: {current_url}"

        logger.info(f"브레드크럼 클릭 후 이동된 URL: {current_url}")
