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

    @allure.title("[TC-TOOL-001] 도구 목록 페이지 정상 로드 테스트")
    def test_tools_page_loads(self, logged_in_driver, base_url):
        """
        [TC-TOOL-001] 로그인된 사용자가 도구 목록 페이지에 정상 접근할 수 있어야 한다.
        """
        # 1. Page Object 초기화
        tool_page = ToolPage(logged_in_driver, base_url)

        # 2. 도구 목록 페이지 이동
        tool_page.open()

        # 3. 페이지 로드 검증
        is_loaded = tool_page.is_tools_page_loaded()
        assert is_loaded is True, "도구 목록 페이지('/ai-helpy-chat/tools') 로드에 실패했습니다."

        logger.info("도구 목록 페이지 정상 로드 확인")

    @allure.title("[TC-TOOL-002] 퀴즈 생성 도구 실행 및 응답 수신 테스트")
    def test_generate_quiz_from_topic(self, logged_in_driver, base_url):
        """
        [TC-TOOL-002] 로그인된 사용자는 퀴즈 생성 도구에서 주제를 입력하면 AI가 퀴즈를 생성해야 한다.
        """
        # 1. Page Object 초기화
        tool_page = ToolPage(logged_in_driver, base_url)

        # 2. 도구 목록 페이지로 이동
        tool_page.open()

        # 3. 퀴즈 생성 도구 클릭 (data-ai-tool-ident 속성 활용)
        tool_page.click_tool_by_ident("create_quiz_from_context")

        # 4. 주제 입력 및 전송
        test_topic = "소프트웨어 QA의 기본 개념"
        tool_page.enter_input(test_topic)
        tool_page.send()

        # 5. AI 응답 대기 및 검증
        response_text = tool_page.wait_for_response()

        assert response_text is not None, "퀴즈 생성 도구 응답 요소를 찾을 수 없습니다."
        assert len(response_text.strip()) > 0, "퀴즈 생성 도구 응답 텍스트가 비어있습니다."

        logger.info(f"입력 주제: {test_topic}")
        logger.info(f"퀴즈 생성 응답 내용: {response_text}")
