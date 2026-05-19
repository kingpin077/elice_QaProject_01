# -*- coding: utf-8 -*-
"""
AI 도구 (퀴즈 생성) 기능에 대한 UI 시나리오 테스트 스크립트.
"""

import time
import allure
import logging
from pages.tool_page import ToolPage
from pages.tool_question_page import ToolQuestionPage

logger = logging.getLogger(__name__)


@allure.feature("도구 기능")
@allure.story("퀴즈 생성 도구")
class TestToolQuestion:
    """AI 퀴즈 생성 도구 검증 테스트 스위트"""

    @allure.title("[TQ-001] 퀴즈 생성 페이지 브레드크럼 '도구 목록' 클릭 이동 테스트")
    def test_tq001_breadcrumb_to_tools_list(self, logged_in_driver, base_url):
        """
        [TQ-001] 퀴즈 생성 페이지에서 브레드크럼의 '도구 목록'을 클릭하면
        도구 목록 페이지로 정상 이동되어야 한다.
        """
        quiz_page = ToolQuestionPage(logged_in_driver, base_url)
        tool_page = ToolPage(logged_in_driver, base_url)

        # 1. 퀴즈 생성 페이지 접속
        quiz_page.open()
        time.sleep(3)

        # 2. 브레드크럼 '도구 목록' 클릭
        quiz_page.click_breadcrumb_tools()
        time.sleep(3)

        # 3. 도구 목록 페이지로 이동 검증
        assert tool_page.is_tools_page_loaded(), \
            "브레드크럼 클릭 후 도구 목록 페이지로 이동되지 않았습니다."

        current_url = logged_in_driver.current_url
        assert "/ai-helpy-chat/tools/" not in current_url, \
            f"퀴즈 도구 페이지에서 벗어나지 못했습니다. 현재 URL: {current_url}"

        logger.info(f"브레드크럼 클릭 후 이동된 URL: {current_url}")

    @allure.title("[TQ-008] 필수 항목 미선택 시 생성 버튼 비활성화 여부 확인")
    def test_tq008_generate_button_disabled_until_all_required_fields_filled(self, logged_in_driver, base_url):
        """
        [TQ-008] 유형, 난이도, 주제가 모두 입력되어야 [생성] 버튼이 활성화되며,
        하나라도 빠지면 버튼이 비활성화 상태를 유지해야 한다.

        사전 조건:
        - 사용자가 로그인된 상태여야 한다.
        - 퀴즈 생성 페이지에 접근 가능한 상태여야 한다.
        - 필수 입력 항목은 유형, 난이도, 주제 총 3가지임을 확인한다.
        """
        quiz_page = ToolQuestionPage(logged_in_driver, base_url)

        # 1. 퀴즈 생성 페이지 접속
        quiz_page.open()
        time.sleep(3)

        # 주제 입력창 캐시 제거 (이전 세션 결과가 남아있을 수 있음)
        quiz_page.clear_topic()
        time.sleep(3)

        # 2. 아무것도 입력하지 않은 초기 상태 → 버튼 비활성화 확인
        assert not quiz_page.is_generate_button_enabled(), \
            "[실패] 초기 상태(빈 폼)에서 [생성] 버튼이 활성화되어 있습니다."
        logger.info("Step 2 통과: 초기 상태에서 [생성] 버튼 비활성화 확인")
        time.sleep(3)

        # 3. [유형]만 선택 → 버튼 여전히 비활성화 확인
        quiz_page.select_type("주관식")
        time.sleep(3)
        assert not quiz_page.is_generate_button_enabled(), \
            "[실패] [유형]만 선택한 상태에서 [생성] 버튼이 활성화되어 있습니다."
        logger.info("Step 3 통과: [유형]만 선택한 상태에서 [생성] 버튼 비활성화 확인")

        # 4. [유형] + [난이도] 선택 → 버튼 여전히 비활성화 확인
        quiz_page.select_difficulty("상")
        time.sleep(3)
        assert not quiz_page.is_generate_button_enabled(), \
            "[실패] [유형]+[난이도]만 선택한 상태에서 [생성] 버튼이 활성화되어 있습니다."
        logger.info("Step 4 통과: [유형]+[난이도] 선택 상태에서 [생성] 버튼 비활성화 확인")

        # 5. [유형] + [난이도] + [주제] 모두 입력 → 버튼 활성화 확인
        quiz_page.enter_topic("소프트웨어 QA의 기본 개념")
        time.sleep(3)
        assert quiz_page.is_generate_button_enabled(), \
            "[실패] 모든 항목을 입력했으나 [생성] 버튼이 비활성화 상태입니다."
        logger.info("Step 5 통과: 모든 항목 입력 후 [생성] 버튼 활성화 확인")

    @allure.title("[TQ-009] 주제 미입력 시 생성 버튼 비활성화, 입력 시 활성화 확인")
    def test_tq009_generate_button_requires_topic(self, logged_in_driver, base_url):
        """
        [TQ-009] 유형·난이도가 선택된 상태에서도 주제가 비어 있으면 [생성] 버튼이
        비활성화되어야 하며, 주제 입력 후 활성화되어야 한다.

        설계 의도:
        - 페이지 로드 시 이전 세션 결과가 캐시될 수 있어 초기 빈 폼 상태에
          의존하지 않고, 주제 필드만 직접 제어하여 버튼 상태를 검증한다.
        """
        quiz_page = ToolQuestionPage(logged_in_driver, base_url)

        # 1. 퀴즈 생성 페이지 접속 (유형·난이도는 이전 세션으로 선택된 상태)
        quiz_page.open()
        time.sleep(3)

        # 2. 주제를 지움 → 버튼 비활성화 확인
        quiz_page.clear_topic()
        time.sleep(3)
        assert not quiz_page.is_generate_button_enabled(), \
            "[실패] 주제가 비어 있는 상태에서 [생성] 버튼이 활성화되어 있습니다."
        logger.info("Step 2 통과: 주제 미입력 상태에서 [생성] 버튼 비활성화 확인")

        # 3. 주제 입력 → 버튼 활성화 확인
        quiz_page.enter_topic("소프트웨어 QA의 기본 개념")
        time.sleep(3)
        assert quiz_page.is_generate_button_enabled(), \
            "[실패] 주제를 입력했으나 [생성] 버튼이 비활성화 상태입니다."
        logger.info("Step 3 통과: 주제 입력 후 [생성]버튼 활성화 확인")
