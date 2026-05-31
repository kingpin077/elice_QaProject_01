# -*- coding: utf-8 -*-
"""
퀴즈 생성 도구 페이지의 UI 요소와 액션을 정의한 Page Object 클래스.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException
from .base_page import BasePage
from .tool_page import ToolPage


class ToolQuizPage(BasePage):
    """퀴즈 생성 도구 페이지 조작 클래스"""
    TOOL_INDEX = 4
    # Locators (실제 HTML 기반)
    BREADCRUMB_TOOLS    = (By.CSS_SELECTOR, "a[href='/ai-helpy-chat/tools']")
    DROPDOWN_LISTBOX    = (By.CSS_SELECTOR, "[role='listbox']")
    TYPE_COMBOBOX       = (By.ID, "mui-component-select-quiz_configs.0.option_type")
    DIFFICULTY_COMBOBOX = (By.ID, "mui-component-select-quiz_configs.0.difficulty")
    TOPIC_INPUT         = (By.CSS_SELECTOR, "textarea[name='content']")
    GENERATE_BTN        = (By.CSS_SELECTOR, "button[form='tool-factory-create_quiz_from_context']")
    DIALOG_CONFIRM_BTN  = (By.CSS_SELECTOR, "[role='dialog'] button[type='submit'][form='tool-factory-create_quiz_from_context']")
    # 생성된 문제 텍스트 영역
    QUESTION_TEXT       = (By.CSS_SELECTOR, "div.elice-aichat__markdown")

    _TYPE_VALUE = {
        "객관식 (단일 선택)": "0",
        "객관식 (복수 선택)": "1",
        "주관식":             "3",
    }
    _DIFFICULTY_VALUE = {
        "상": "Level3",
        "중": "Level2",
        "하": "Level1",
    }

    def __init__(self, driver, base_url):
        super().__init__(driver)
        self.base_url = base_url
        self.long_wait = WebDriverWait(driver, 60)

    def open(self):
        """도구 목록 페이지에서 data-index로 퀴즈 생성 도구 진입"""
        tool_page = ToolPage(self.driver, self.base_url)
        tool_page.open()
        tool_page.click_tool_by_index(self.TOOL_INDEX)
        self.wait.until(EC.visibility_of_element_located(self.TYPE_COMBOBOX))

    def click_breadcrumb_tools(self):
        """브레드크럼 '도구 목록' 클릭 → 목록 페이지로 이동"""
        self.click(self.BREADCRUMB_TOOLS)

    def select_type(self, type_text):
        """유형 드롭다운에서 항목 선택 후 드롭다운 닫힘 대기"""
        self.click(self.TYPE_COMBOBOX)
        value = self._TYPE_VALUE[type_text]
        option = (By.CSS_SELECTOR, f"li[role='option'][data-value='{value}']")
        self.click(option)
        self.wait.until(EC.invisibility_of_element_located(self.DROPDOWN_LISTBOX))

    def select_difficulty(self, difficulty_text):
        """난이도 드롭다운에서 항목 선택 후 드롭다운 닫힘 대기"""
        self.click(self.DIFFICULTY_COMBOBOX)
        value = self._DIFFICULTY_VALUE[difficulty_text]
        option = (By.CSS_SELECTOR, f"li[role='option'][data-value='{value}']")
        self.click(option)
        self.wait.until(EC.invisibility_of_element_located(self.DROPDOWN_LISTBOX))

    def enter_topic(self, topic_text):
        """주제 입력창에 텍스트 입력"""
        self.enter_text(self.TOPIC_INPUT, topic_text)

    def clear_topic(self):
        """주제 입력창을 비움 후 빈 상태 대기"""
        element = self.wait.until(EC.visibility_of_element_located(self.TOPIC_INPUT))
        element.click()
        element.send_keys(Keys.CONTROL, 'a')
        element.send_keys(Keys.DELETE)
        self.wait.until(lambda d: d.find_element(*self.TOPIC_INPUT).get_attribute('value') == '')

    def wait_for_button_enabled(self):
        """생성 버튼이 활성화될 때까지 대기"""
        self.wait.until(lambda d: d.find_element(*self.GENERATE_BTN).is_enabled())

    def wait_for_button_disabled(self):
        """생성 버튼이 비활성화될 때까지 대기"""
        self.wait.until(lambda d: not d.find_element(*self.GENERATE_BTN).is_enabled())

    def is_generate_button_enabled(self):
        """생성 버튼 활성화 여부 반환"""
        btn = self.wait.until(EC.presence_of_element_located(self.GENERATE_BTN))
        return btn.is_enabled()

    def click_generate(self):
        """생성 버튼 클릭"""
        self.click(self.GENERATE_BTN)

    def click_regenerate(self):
        """다시 생성 버튼 클릭 후 확인 모달이 뜨면 모달의 '다시 생성'까지 클릭.
        이전 결과가 없어 모달이 뜨지 않으면 바로 생성 시작."""
        WebDriverWait(self.driver, 60).until(EC.element_to_be_clickable(self.GENERATE_BTN)).click()
        try:
            WebDriverWait(self.driver, 10).until(EC.element_to_be_clickable(self.DIALOG_CONFIRM_BTN)).click()
        except TimeoutException:
            pass

    def wait_for_response(self):
        """퀴즈 생성 완료 대기 (버튼 재활성화 기준) 후 문제 텍스트 반환"""
        self.long_wait.until(EC.element_to_be_clickable(self.GENERATE_BTN))
        return self.driver.find_element(*self.QUESTION_TEXT).text

    def wait_for_new_response(self):
        """다시 생성 완료 대기 (버튼 재활성화 기준) 후 문제 텍스트 반환"""
        self.long_wait.until(EC.element_to_be_clickable(self.GENERATE_BTN))
        return self.driver.find_element(*self.QUESTION_TEXT).text

    def capture_screenshot(self):
        """현재 화면을 PNG 바이트로 캡처하여 반환"""
        return self.driver.get_screenshot_as_png()
