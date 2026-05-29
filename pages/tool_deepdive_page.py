# -*- coding: utf-8 -*-
"""
심층 조사 도구 페이지의 UI 요소와 액션을 정의한 Page Object 클래스.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException
from .base_page import BasePage
from .tool_page import ToolPage


class ToolDeepdivePage(BasePage):
    """심층 조사 도구 페이지 조작 클래스"""
    TOOL_INDEX = 5

    BREADCRUMB_TOOLS    = (By.CSS_SELECTOR, "a[href='/ai-helpy-chat/tools']")
    TOPIC_INPUT         = (By.CSS_SELECTOR, "input[name='topic']")
    INSTRUCTIONS_INPUT  = (By.CSS_SELECTOR, "textarea[name='instructions']:not([aria-hidden='true'])")
    GENERATE_BTN        = (By.CSS_SELECTOR, "button[form='tool-factory-do_deep_research']")
    TOPIC_ERROR_MSG        = (By.CSS_SELECTOR, "p.MuiFormHelperText-root.Mui-error")
    INSTRUCTIONS_ERROR_MSG = (By.CSS_SELECTOR, "div.MuiFormControl-root:has(textarea[name='instructions']) p.MuiFormHelperText-root.Mui-error")
    CONFIRM_REGEN_BTN      = (By.CSS_SELECTOR, "[role='dialog'] button[form='tool-factory-do_deep_research']")
    CANCEL_REGEN_BTN       = (By.CSS_SELECTOR, "[role='dialog'] button[type='button']")
    RESULT_SUCCESS_MSG     = (By.CSS_SELECTOR, "svg[data-testid='circle-checkIcon']")
    RESULT_CONTENT      = (By.CSS_SELECTOR, "div.elice-aichat__markdown")

    def __init__(self, driver, base_url):
        super().__init__(driver)
        self.base_url = base_url
        self.long_wait = WebDriverWait(driver, 2400)  # 심층 조사 최대 40분 대기

    def open(self):
        """도구 목록 페이지에서 data-index로 심층 조사 도구 진입"""
        tool_page = ToolPage(self.driver, self.base_url)
        tool_page.open()
        tool_page.click_tool_by_index(self.TOOL_INDEX)
        self.wait.until(EC.visibility_of_element_located(self.TOPIC_INPUT))

    def click_breadcrumb_tools(self):
        """브레드크럼 '도구 목록' 클릭 → 목록 페이지로 이동"""
        self.click(self.BREADCRUMB_TOOLS)

    def enter_topic(self, text):
        """주제 입력창에 텍스트 입력"""
        self.enter_text(self.TOPIC_INPUT, text)

    def clear_topic(self):
        """주제 입력창을 비움"""
        element = self.wait.until(EC.visibility_of_element_located(self.TOPIC_INPUT))
        element.click()
        element.send_keys(Keys.CONTROL, 'a')
        element.send_keys(Keys.DELETE)

    def click_generate(self):
        """생성(또는 다시 생성) 버튼 클릭"""
        self.click(self.GENERATE_BTN)

    def cancel_dialog_if_present(self):
        """확인 모달이 떠 있으면 '취소' 클릭. 모달이 없으면 무시."""
        try:
            WebDriverWait(self.driver, 5).until(EC.element_to_be_clickable(self.CANCEL_REGEN_BTN)).click()
        except TimeoutException:
            pass

    def click_regenerate(self):
        """다시 생성 버튼 클릭 후 확인 모달이 뜨면 모달의 '다시 생성'까지 클릭.
        이전 결과가 없어 모달이 뜨지 않으면 바로 생성 시작."""
        WebDriverWait(self.driver, 60).until(EC.element_to_be_clickable(self.GENERATE_BTN)).click()
        try:
            WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable(self.CONFIRM_REGEN_BTN)).click()
        except TimeoutException:
            pass

    def clear_instructions(self):
        """지시사항 입력창을 비움"""
        element = self.wait.until(EC.visibility_of_element_located(self.INSTRUCTIONS_INPUT))
        element.click()
        element.send_keys(Keys.CONTROL, 'a')
        element.send_keys(Keys.DELETE)

    def enter_instructions(self, text):
        """지시사항 입력창에 텍스트 입력"""
        self.enter_text(self.INSTRUCTIONS_INPUT, text)

    def is_generate_button_enabled(self):
        """생성(또는 다시 생성) 버튼 활성화 여부 반환"""
        btn = self.wait.until(EC.presence_of_element_located(self.GENERATE_BTN))
        return btn.is_enabled()

    def wait_for_button_disabled(self):
        """생성 버튼이 비활성화될 때까지 대기"""
        self.wait.until(lambda d: not d.find_element(*self.GENERATE_BTN).is_enabled())

    def wait_for_response(self):
        """심층 조사 생성 완료 메시지 대기 후 결과 텍스트 반환 (이전 결과 없을 때)"""
        self.long_wait.until(EC.visibility_of_element_located(self.RESULT_SUCCESS_MSG))
        return self.driver.find_element(*self.RESULT_CONTENT).text

    def wait_for_new_response(self):
        """다시 생성 후 이전 결과 사라짐 대기 → 새 결과 나타남 대기 후 결과 텍스트 반환.
        이전 결과가 없어 메시지가 처음부터 없는 경우에도 정상 동작한다."""
        self.long_wait.until(EC.invisibility_of_element_located(self.RESULT_SUCCESS_MSG))
        self.long_wait.until(EC.visibility_of_element_located(self.RESULT_SUCCESS_MSG))
        return self.driver.find_element(*self.RESULT_CONTENT).text

    def is_topic_error_visible(self):
        """주제 유효성 에러 메시지 노출 여부 반환"""
        try:
            element = self.wait.until(EC.visibility_of_element_located(self.TOPIC_ERROR_MSG))
            return "1자 이상 500자 이하로 입력해주세요" in element.text
        except TimeoutException:
            return False

    def is_instructions_error_visible(self):
        """지시사항 유효성 에러 메시지 노출 여부 반환"""
        try:
            self.wait.until(EC.visibility_of_element_located(self.INSTRUCTIONS_ERROR_MSG))
            return True
        except TimeoutException:
            return False
