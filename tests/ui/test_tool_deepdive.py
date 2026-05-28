# -*- coding: utf-8 -*-
"""
도구 - 심층 조사 기능에 대한 UI 시나리오 테스트 스크립트.
TI-001 ~
"""
"""
pytest -m smoke tests/ui/test_tool_deepdive.py          # smoke 테스트만 빠르게 실행
pytest -m "not smoke" tests/ui/test_tool_deepdive.py    # smoke 테스트 제외 실행(비중요 케이스만)
pytest tests/ui/test_tool_deepdive.py                   # 전체 실행
allure serve allure-results                             # Allure 리포트 생성
"""

import os
import pytest
import allure
import logging
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException
from pages.login_page import LoginPage
from pages.signup_page import SignupPage
from pages.tool_page import ToolPage
from pages.tool_deepdive_page import ToolDeepdivePage

logger = logging.getLogger(__name__)

SCREENSHOT_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "screenshots", "Test_Deepdive")


def save_screenshot(screenshot_bytes, filename):
    """스크린샷을 로컬 파일로 저장"""
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    filepath = os.path.join(SCREENSHOT_DIR, filename)
    with open(filepath, "wb") as f:
        f.write(screenshot_bytes)
    logger.info(f"스크린샷 저장: {filepath}")


@allure.severity(allure.severity_level.TRIVIAL)
@allure.feature("도구 기능")
@allure.story("심층 조사 도구")
class TestToolDeepdiveBreadcrumb:
    """브레드크럼 네비게이션 검증"""

    @allure.title("[TI-001] 심층 조사 페이지 브레드크럼 '도구 목록' 클릭 이동 테스트")
    def test_ti001_breadcrumb_to_tools_list(self, logged_in_driver, base_url):
        """
        [TI-001] 심층 조사 페이지에서 브레드크럼의 '도구 목록'을 클릭하면
        도구 목록 페이지로 정상 이동되어야 한다.
        """
        deepdive_page = ToolDeepdivePage(logged_in_driver, base_url)
        tool_page = ToolPage(logged_in_driver, base_url)

        deepdive_page.open()

        deepdive_page.click_breadcrumb_tools()

        assert tool_page.is_tools_page_loaded(), \
            "브레드크럼 클릭 후 도구 목록 페이지로 이동되지 않았습니다."

        current_url = logged_in_driver.current_url
        assert "/ai-helpy-chat/tools/" not in current_url, \
            f"심층 조사 도구 페이지에서 벗어나지 못했습니다. 현재 URL: {current_url}"

        logger.info(f"브레드크럼 클릭 후 이동된 URL: {current_url}")


@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("도구 기능")
@allure.story("심층 조사 도구")
class TestToolDeepdiveButtonState:
    """생성 버튼 활성화 상태 검증"""

    @allure.title("[TI-002] 주제 미입력 시 생성(다시 생성) 버튼 비활성화 여부 확인")
    def test_ti002_generate_button_disabled_when_topic_empty(self, logged_in_driver, base_url):
        """
        [TI-002] 주제와 지시사항을 모두 비운 상태에서
        생성(또는 다시 생성) 버튼이 비활성화되어야 한다.
        주제 미입력 시 '1자 이상 500자 이하로 입력해주세요' 에러 메시지도 노출되어야 한다.
        """
        deepdive_page = ToolDeepdivePage(logged_in_driver, base_url)

        with allure.step("심층 조사 페이지 접속"):
            deepdive_page.open()

        with allure.step("주제 입력창 초기화"):
            deepdive_page.clear_topic()

        with allure.step("지시사항 입력창 초기화"):
            deepdive_page.clear_instructions()

        with allure.step("생성 버튼 비활성화 대기"):
            deepdive_page.wait_for_button_disabled()

        with allure.step("생성 버튼 비활성화 여부 검증"):
            assert not deepdive_page.is_generate_button_enabled(), \
                "[실패] 주제와 지시사항이 모두 비어있는 상태에서 생성 버튼이 활성화되어 있습니다."
            logger.info("생성(다시 생성) 버튼 비활성화 확인")

        with allure.step("주제 미입력 에러 메시지 노출 검증"):
            assert deepdive_page.is_topic_error_visible(), \
                "[실패] 주제 미입력 시 '1자 이상 500자 이하로 입력해주세요' 메시지가 노출되지 않습니다."
            logger.info("주제 유효성 에러 메시지 노출 확인")

    @allure.title("[TI-003] 지시사항 입력 후 주제 미입력 시 생성(다시 생성) 버튼 비활성화 여부 확인")
    def test_ti003_generate_button_disabled_when_only_instructions_filled(self, logged_in_driver, base_url):
        """
        [TI-003] 지시사항을 입력해도 주제가 비어있으면
        생성(또는 다시 생성) 버튼이 비활성화되어야 한다.
        """
        deepdive_page = ToolDeepdivePage(logged_in_driver, base_url)

        with allure.step("심층 조사 페이지 접속"):
            deepdive_page.open()

        with allure.step("주제 입력창 초기화"):
            deepdive_page.clear_topic()

        with allure.step("지시사항 입력"):
            deepdive_page.enter_instructions("최신 자료를 기반으로 작성해주세요.")

        with allure.step("생성 버튼 비활성화 대기"):
            deepdive_page.wait_for_button_disabled()

        with allure.step("생성 버튼 비활성화 여부 검증"):
            assert not deepdive_page.is_generate_button_enabled(), \
                "[실패] 지시사항만 입력된 상태(주제 미입력)에서 생성 버튼이 활성화되어 있습니다."
            logger.info("지시사항 입력 + 주제 미입력 상태에서 생성(다시 생성) 버튼 비활성화 확인")

    @allure.title("[TI-004] 주제만 입력 시 생성(다시 생성) 버튼 활성화 여부 확인")
    def test_ti004_generate_button_enabled_when_only_topic_filled(self, logged_in_driver, base_url):
        """
        [TI-004] 지시사항은 선택 항목이므로 주제만 입력해도
        생성(또는 다시 생성) 버튼이 활성화되어야 한다.
        """
        deepdive_page = ToolDeepdivePage(logged_in_driver, base_url)

        with allure.step("심층 조사 페이지 접속"):
            deepdive_page.open()

        with allure.step("지시사항 입력창 초기화"):
            deepdive_page.clear_instructions()

        with allure.step("주제 입력: '파이썬'"):
            deepdive_page.clear_topic()
            deepdive_page.enter_topic("파이썬")

        with allure.step("생성 버튼 활성화 여부 검증"):
            assert deepdive_page.is_generate_button_enabled(), \
                "[실패] 주제만 입력한 상태에서 생성 버튼이 비활성화되어 있습니다."
            logger.info("주제만 입력한 상태에서 생성(다시 생성) 버튼 활성화 확인")

    @allure.title("[TI-005] 주제에 공백만 입력 시 경고 메시지 노출 확인")
    def test_ti005_error_message_when_topic_is_whitespace(self, logged_in_driver, base_url):
        """
        [TI-005] 주제 입력란에 스페이스만 입력한 경우
        공백은 유효한 입력으로 처리되지 않아야 하며,
        '1자 이상 500자 이하로 입력해주세요' 경고 메시지가 노출되어야 한다.
        """
        deepdive_page = ToolDeepdivePage(logged_in_driver, base_url)

        with allure.step("심층 조사 페이지 접속"):
            deepdive_page.open()

        with allure.step("주제 입력창에 공백(' ') 입력"):
            deepdive_page.enter_topic(" ")

        with allure.step("생성 버튼 상태 확인 — 활성화 시 클릭 후 확인 모달 취소"):
            if deepdive_page.is_generate_button_enabled():
                deepdive_page.click_generate()
                deepdive_page.cancel_dialog_if_present()

        with allure.step("생성 버튼 비활성화 여부 검증"):
            assert not deepdive_page.is_generate_button_enabled(), \
                "[실패] 공백만 입력한 상태에서 생성 버튼이 활성화되어 있습니다."
            logger.info("공백 입력 후 생성 버튼 비활성화 확인")

        with allure.step("경고 메시지 노출 검증"):
            assert deepdive_page.is_topic_error_visible(), \
                "[실패] 공백 입력 시 '1자 이상 500자 이하로 입력해주세요' 경고 메시지가 노출되지 않습니다."
            logger.info("공백 입력 시 경고 메시지 노출 확인")

    @allure.title("[TI-006] 주제에 501자 이상 입력 시 경고 메시지 노출 확인")
    def test_ti006_error_message_when_topic_exceeds_max_length(self, logged_in_driver, base_url):
        """
        [TI-006] 주제 입력란에 501자 이상 입력하고 생성 버튼을 클릭하면
        '1자 이상 500자 이하로 입력해주세요' 경고 메시지가 노출되어야 한다.
        """
        deepdive_page = ToolDeepdivePage(logged_in_driver, base_url)
        long_topic = "가" * 501

        with allure.step("심층 조사 페이지 접속"):
            deepdive_page.open()

        with allure.step("주제 입력창 초기화 후 501자 입력"):
            deepdive_page.clear_topic()
            deepdive_page.enter_topic(long_topic)

        with allure.step("생성 버튼 상태 확인 — 활성화 시 클릭 후 확인 모달 취소"):
            if deepdive_page.is_generate_button_enabled():
                deepdive_page.click_generate()
                deepdive_page.cancel_dialog_if_present()

        with allure.step("경고 메시지 노출 검증"):
            assert deepdive_page.is_topic_error_visible(), \
                "[실패] 501자 입력 후 '1자 이상 500자 이하로 입력해주세요' 경고 메시지가 노출되지 않습니다."
            logger.info("501자 입력 시 경고 메시지 노출 확인")

    @allure.title("[TI-007] 지시사항에 2000자 초과 입력 시 경고 메시지 노출 확인")
    def test_ti007_error_message_when_instructions_exceeds_max_length(self, logged_in_driver, base_url):
        """
        [TI-007] 주제는 정상 입력하고 지시사항에 2001자 이상 입력하면
        '2000자 이하로 입력해주세요' 경고 메시지가 노출되어야 한다.
        """
        deepdive_page = ToolDeepdivePage(logged_in_driver, base_url)
        long_instructions = "가" * 2001

        with allure.step("심층 조사 페이지 접속"):
            deepdive_page.open()

        with allure.step("주제 입력창 초기화 후 '파이썬' 입력"):
            deepdive_page.clear_topic()
            deepdive_page.enter_topic("파이썬")

        with allure.step("지시사항 입력창 초기화 후 2001자 입력"):
            deepdive_page.clear_instructions()
            deepdive_page.enter_instructions(long_instructions)

        with allure.step("생성 버튼 상태 확인 — 활성화 시 클릭 후 확인 모달 취소"):
            if deepdive_page.is_generate_button_enabled():
                deepdive_page.click_generate()
                deepdive_page.cancel_dialog_if_present()

        with allure.step("경고 메시지 노출 검증"):
            assert deepdive_page.is_instructions_error_visible(), \
                "[실패] 2001자 입력 후 '2000자 이하로 입력해주세요' 경고 메시지가 노출되지 않습니다."
            logger.info("지시사항 2001자 입력 시 경고 메시지 노출 확인")


@pytest.mark.smoke
@allure.severity(allure.severity_level.CRITICAL)
@allure.feature("도구 기능")
@allure.story("심층 조사 도구")
class TestToolDeepdiveGeneration:
    """심층 조사 생성 결과 검증"""

    @allure.title("[TI-008] 주제·지시사항 입력 후 심층 조사 생성 확인")
    def test_ti008_deepdive_result_generated(self, logged_in_driver, base_url, test_user):
        """
        [TI-008] 주제와 지시사항을 입력하고 생성(다시 생성)을 실행했을 때
        심층 조사 결과가 정상적으로 생성되어야 한다.
        """
        deepdive_page = ToolDeepdivePage(logged_in_driver, base_url)

        with allure.step("심층 조사 페이지 접속"):
            deepdive_page.open()

        with allure.step("주제 입력: '고양이'"):
            deepdive_page.clear_topic()
            deepdive_page.enter_topic("고양이")

        with allure.step("지시사항 입력: '고양이의 종류를 설명'"):
            deepdive_page.clear_instructions()
            deepdive_page.enter_instructions("고양이의 종류를 설명")

        with allure.step("생성(다시 생성) 버튼 클릭"):
            deepdive_page.click_regenerate()

        with allure.step("심층 조사 결과 생성 완료 대기"):
            result = deepdive_page.wait_for_new_response()

        with allure.step("결과 텍스트 존재 여부 검증"):
            assert result, "[실패] 심층 조사 결과가 생성되지 않았습니다."
            logger.info(f"심층 조사 결과 생성 완료: {result[:200]}...")

        with allure.step("결과 확인용 브라우저 열기 (수동 다운로드용)"):
            options = Options()
            options.add_experimental_option("detach", True)
            review_driver = webdriver.Chrome(options=options)

            login_page = LoginPage(review_driver, base_url)
            signup_page = SignupPage(review_driver)
            login_page.open()
            login_page.login(test_user["id"], test_user["pw"])
            try:
                signup_page.agree_and_submit()
            except TimeoutException:
                pass

            deepdive_review = ToolDeepdivePage(review_driver, base_url)
            deepdive_review.open()
            logger.info("결과 확인용 브라우저가 열렸습니다. 다운로드 후 직접 닫아주세요.")
"""자동 다운로드로 변경 예정"""