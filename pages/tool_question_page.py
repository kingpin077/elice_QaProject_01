# -*- coding: utf-8 -*-
"""
퀴즈 생성 도구 페이지의 UI 요소와 액션을 정의한 Page Object 클래스.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from .base_page import BasePage


class ToolQuestionPage(BasePage):
    """퀴즈 생성 도구 페이지 조작 클래스"""

    TOOL_ID = "98b00265-c2fb-43cc-8785-5330e18f8c28"

    # Locators (실제 HTML 기반)
    BREADCRUMB_TOOLS = (By.CSS_SELECTOR, "a[href='/ai-helpy-chat/tools']")
    TYPE_COMBOBOX     = (By.ID, "mui-component-select-quiz_configs.0.option_type")
    DIFFICULTY_COMBOBOX = (By.ID, "mui-component-select-quiz_configs.0.difficulty")
    TOPIC_INPUT       = (By.CSS_SELECTOR, "textarea[name='content']")
    GENERATE_BTN      = (By.CSS_SELECTOR, "button[form='tool-factory-create_quiz_from_context']")

    def __init__(self, driver, base_url):
        super().__init__(driver)
        self.base_url = base_url
        self.long_wait = WebDriverWait(driver, 60)

    def open(self):
        """퀴즈 생성 도구 페이지로 직접 이동"""
        self.driver.get(f"{self.base_url}/ai-helpy-chat/tools/{self.TOOL_ID}")

    def click_breadcrumb_tools(self):
        """브레드크럼 '도구 목록' 클릭 → 목록 페이지로 이동"""
        self.click(self.BREADCRUMB_TOOLS)

    def select_type(self, type_text):
        """유형 드롭다운에서 항목 선택"""
        self.click(self.TYPE_COMBOBOX)
        option = (By.XPATH, f"//li[@role='option' and contains(normalize-space(), '{type_text}')]")
        self.click(option)

    def select_difficulty(self, difficulty_text):
        """난이도 드롭다운에서 항목 선택"""
        self.click(self.DIFFICULTY_COMBOBOX)
        option = (By.XPATH, f"//li[@role='option' and contains(normalize-space(), '{difficulty_text}')]")
        self.click(option)

    def enter_topic(self, topic_text):
        """주제 입력창에 텍스트 입력"""
        self.enter_text(self.TOPIC_INPUT, topic_text)

    def clear_topic(self):
        """주제 입력창을 비움 (Ctrl+A → Delete로 React 상태 트리거)"""
        element = self.wait.until(EC.visibility_of_element_located(self.TOPIC_INPUT))
        element.click()
        element.send_keys(Keys.CONTROL, 'a')
        element.send_keys(Keys.DELETE)

    def is_generate_button_enabled(self):
        """생성 버튼 활성화 여부 반환"""
        btn = self.wait.until(EC.presence_of_element_located(self.GENERATE_BTN))
        return btn.is_enabled()

    def click_generate(self):
        """생성 버튼 클릭"""
        self.click(self.GENERATE_BTN)

    def wait_for_response(self):
        """퀴즈 생성 완료(data-status='complete') 대기 후 텍스트 반환"""
        locator = (By.CSS_SELECTOR, "div.elice-aichat__markdown[data-status='complete']")
        return self.long_wait.until(EC.visibility_of_element_located(locator)).text
