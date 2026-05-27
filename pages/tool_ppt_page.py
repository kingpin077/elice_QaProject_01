from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.keys import Keys
from .base_page import BasePage
from .tool_page import ToolPage


class ToolPptPage(BasePage):
    """PPT 생성 페이지의 액션을 정의하는 클래스"""

    TOOL_INDEX = 3

    # PPT 주제 입력창
    PPT_TOPIC_INPUT = (By.CSS_SELECTOR, "input[name='topic']")

    # PPT 지시사항 입력창
    PPT_INSTRUCTION_INPUT = (By.CSS_SELECTOR, "textarea[name='instructions']:not([aria-hidden='true'])")

    # 슬라이드 수 입력창
    SLIDES_COUNT_INPUT = (By.CSS_SELECTOR, "input[name='slides_count']")

    # 섹션 수 입력창
    SECTION_COUNT_INPUT = (By.CSS_SELECTOR,"input[name='section_count']")

    # 심층조사 모드
    DEEP_RESEARCH_SWITCH = (By.CSS_SELECTOR,"input[name='simple_mode'][type='checkbox']")

    # PPT 생성 / 다시 생성 버튼
    PPT_GENERATE_BUTTON = (By.CSS_SELECTOR, "button[type='submit'][form='tool-factory-create_pptx']")
    
    # 결과 다시 생성하기 창 다시 생성 버튼
    REGENERATE_CONFIRM_BUTTON = (By.CSS_SELECTOR, "div[role='dialog'] button[type='submit'][form='tool-factory-create_pptx']")

    # PPT 생성 결과 다운로드 버튼
    PPT_RESULT_DOWNLOAD_BUTTON = (By.CSS_SELECTOR, "a[href*='elicebackendstorage.blob.core.windows.net'][target='_blank']")

    # 입력 제한 메시지
    LIMIT_MESSAGE = (By.CSS_SELECTOR, "p.MuiFormHelperText-root")



    def __init__(self, driver, base_url):
        super().__init__(driver)
        self.base_url = base_url
        self.long_wait = WebDriverWait(driver, 300)

    def clear_and_enter_text(self, locator, text):
        """입력칸의 기존 내용을 지우고 새 텍스트를 입력합니다."""
        element = self.wait.until(EC.element_to_be_clickable(locator))

        element.click()
        element.send_keys(Keys.CONTROL, "a")
        element.send_keys(Keys.BACKSPACE)
        element.send_keys(str(text))

        # 입력값을 지우고 포커스가 빠지게 하기 위해
        element.send_keys(Keys.TAB)

    def open(self):
        """도구 목록 페이지에서 data-index로 PPT 생성 도구 진입"""
        tool_page = ToolPage(self.driver, self.base_url)
        tool_page.open()

        assert tool_page.is_tools_page_loaded(), ("도구 목록 페이지가 정상적으로 로드되지 않았습니다.")

        tool_page.click_tool_by_index(self.TOOL_INDEX)

    
    def enter_ppt_topic(self, topic):
        """PPT 주제 입력창에 주제를 입력합니다."""
        self.clear_and_enter_text(self.PPT_TOPIC_INPUT, topic)

    def enter_ppt_instruction(self, instruction): 
        """PPT 지시사항 입력창에 지시사항을 입력합니다."""
        self.clear_and_enter_text(self.PPT_INSTRUCTION_INPUT, instruction)

    def enter_slides_count(self, count):
        """PPT 슬라이드 수를 입력합니다."""
        self.clear_and_enter_text(self.SLIDES_COUNT_INPUT, str(count))

    def enter_section_count(self, count):
        """PPT 섹션 수를 입력합니다."""
        self.clear_and_enter_text(self.SECTION_COUNT_INPUT, str(count))

    def click_deep_research_switch(self):
        """심층조사 모드 스위치를 클릭합니다."""
        switch = self.wait.until(EC.presence_of_element_located(self.DEEP_RESEARCH_SWITCH))

        self.driver.execute_script("arguments[0].click();", switch)

    def click_generate_button(self):
        """PPT 생성 또는 다시 생성 버튼을 클릭합니다."""
        generate_button = self.wait.until(EC.element_to_be_clickable(self.PPT_GENERATE_BUTTON))

        generate_button.click()

    def click_confirm_button_if_visible(self):
        """결과 다시 생성하기 팝업창이 뜨면 '다시 생성' 버튼을 클릭합니다."""
        confirm_buttons = self.driver.find_elements(*self.REGENERATE_CONFIRM_BUTTON)

        if confirm_buttons and confirm_buttons[0].is_displayed():
            confirm_buttons[0].click()
            return True

        return False
    
    def wait_for_result_button_ready(self):
        """PPT 생성 결과 다운로드 버튼이 노출될 때까지 대기합니다."""
        return self.long_wait.until(EC.element_to_be_clickable(self.PPT_RESULT_DOWNLOAD_BUTTON))

    def click_result_button(self):
        """PPT 생성 결과 다운로드 버튼을 클릭합니다."""
        result_button = self.long_wait.until(EC.element_to_be_clickable(self.PPT_RESULT_DOWNLOAD_BUTTON))

        result_button.click()

    def get_limit_message_or_none(self, expected_message, timeout=3):
        """입력 제한 메시지가 있으면 반환하고, 없으면 None을 반환합니다."""
        short_wait = WebDriverWait(self.driver, timeout)

        try:
            return short_wait.until(
                lambda driver: next(
                    (
                        message.text
                        for message in driver.find_elements(*self.LIMIT_MESSAGE)
                        if message.is_displayed()
                        and expected_message in message.text
                    ),
                    None
                )
            )
        except TimeoutException:
            return None

    def is_generate_button_enabled(self):
        """PPT 생성 버튼이 활성화 상태인지 확인합니다."""
        buttons = self.driver.find_elements(*self.PPT_GENERATE_BUTTON)

        for button in buttons:
            if button.is_displayed():
                return (
                    button.is_enabled()
                    and button.get_attribute("disabled") is None
                    and button.get_attribute("aria-disabled") != "true"
                )

        return False
    
    def get_input_value(self, locator):
        """입력칸의 현재 value 값을 반환합니다."""
        element = self.wait.until(EC.presence_of_element_located(locator))

        return element.get_attribute("value")

    def get_slides_count_value(self):
        """슬라이드 수 입력칸의 현재 값을 반환합니다."""
        return self.get_input_value(self.SLIDES_COUNT_INPUT)

    def get_section_count_value(self):
        """섹션 수 입력칸의 현재 값을 반환합니다."""
        return self.get_input_value(self.SECTION_COUNT_INPUT)

    # 생성 결과 다운받기 수정 -> 이전 생성된 ppt 다운받기 버튼이 눌리고 있음