from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.keys import Keys
from .base_page import BasePage
from .tool_page import ToolPage
import os
import logging

logger = logging.getLogger(__name__)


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
    
    # 결과 다시 생성하기 팝업창 다시 생성 버튼
    REGENERATE_CONFIRM_BUTTON = (By.CSS_SELECTOR, "div[role='dialog'] button[type='submit'][form='tool-factory-create_pptx']")

    # 결과 다시 생성하기 팝업
    DIALOG_CONTAINER = (By.CSS_SELECTOR,"div.MuiDialog-container[role='presentation']")

    # PPT 생성 결과 다운로드 버튼
    PPT_RESULT_DOWNLOAD_BUTTON = (By.CSS_SELECTOR, "a[href*='elicebackendstorage.blob.core.windows.net'][target='_blank']")

    # 입력 제한 메시지
    LIMIT_MESSAGE = (By.CSS_SELECTOR, "p.MuiFormHelperText-root")

    # PPT 생성 중단 버튼 아이콘
    STOP_GENERATION_ICON = (By.CSS_SELECTOR, "div[role='tabpanel'][data-panel='output'] button svg[data-icon='stop']")

    # 상단 breadcrumb - 도구 목록
    TOOL_LIST_BREADCRUMB = (By.CSS_SELECTOR, "a[href='/ai-helpy-chat/tools']")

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

    def turn_on_deep_research_mode(self):
        """심층조사 모드를 켜진 상태로 만듭니다."""
        switch = self.wait.until(EC.presence_of_element_located(self.DEEP_RESEARCH_SWITCH))

        if not switch.is_selected():
            self.driver.execute_script("arguments[0].click();", switch)

    def turn_off_deep_research_mode(self):
        """심층조사 모드를 꺼진 상태로 만듭니다."""
        switch = self.wait.until(EC.presence_of_element_located(self.DEEP_RESEARCH_SWITCH))

        if switch.is_selected():
            self.driver.execute_script("arguments[0].click();", switch)

    def click_generate_button(self):
        """PPT 생성 또는 다시 생성 버튼을 클릭합니다."""
        generate_button = self.wait.until(EC.element_to_be_clickable(self.PPT_GENERATE_BUTTON))

        generate_button.click()

    def click_confirm_button_if_visible(self, timeout=5):
        """결과 다시 생성하기 팝업창이 뜨면 '다시 생성' 버튼을 클릭합니다."""
        short_wait = WebDriverWait(self.driver, timeout)

        try:
            confirm_button = short_wait.until(EC.element_to_be_clickable(self.REGENERATE_CONFIRM_BUTTON))

            confirm_button.click()

            self.long_wait.until(
                lambda driver: not any(
                    dialog.is_displayed()
                    for dialog in driver.find_elements(*self.DIALOG_CONTAINER)
                )
            )

            return True

        except TimeoutException:
            return False
    
    def get_result_download_href(self):
        """현재 PPT 결과 다운로드 링크를 반환합니다."""
        result_buttons = self.driver.find_elements(*self.PPT_RESULT_DOWNLOAD_BUTTON)

        for button in result_buttons:
            if button.is_displayed() and button.get_attribute("href"):
                return button.get_attribute("href")

        return None
    
    def wait_for_new_result_button(self, before_href):
        """기존 다운로드 링크와 다른 새 결과 다운로드 버튼이 나타날 때까지 대기합니다."""
        return self.long_wait.until(
            lambda driver: next(
                (
                    button
                    for button in driver.find_elements(*self.PPT_RESULT_DOWNLOAD_BUTTON)
                    if button.is_displayed()
                    and button.get_attribute("href")
                    and button.get_attribute("href") != before_href
                ),
                None
            )
        )
    
    def click_result_button(self, result_button=None):
        """PPT 생성 결과 다운로드 버튼을 클릭합니다."""
        if result_button is None:
            result_button = self.long_wait.until(EC.element_to_be_clickable(self.PPT_RESULT_DOWNLOAD_BUTTON))

        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", result_button)

        result_button.click()
#--------------------
    def set_download_directory(self, download_dir):
        """브라우저 다운로드 경로를 지정합니다."""
        os.makedirs(download_dir, exist_ok=True)

        self.driver.execute_cdp_cmd(
            "Page.setDownloadBehavior",
            {
                "behavior": "allow",
                "downloadPath": download_dir
            }
        )

        logger.info(f"[설정] PPT 다운로드 경로 설정 완료: {download_dir}")

    def verify_ppt_file_downloaded(self, download_dir, before_files):
        """다운로드 폴더에 새 pptx 파일이 생성될 때까지 대기하고 검증합니다."""
        def is_download_complete(_):
            current_files = set(os.listdir(download_dir))
            new_files = current_files - before_files

            ppt_files = [
                file for file in new_files
                if file.endswith(".pptx")
            ]

            temp_files = [
                file for file in current_files
                if file.endswith(".crdownload")
            ]

            if ppt_files and not temp_files:
                return max(
                    ppt_files,
                    key=lambda file: os.path.getmtime(os.path.join(download_dir, file))
                )

            return False

        file_name = self.long_wait.until(is_download_complete)
        file_path = os.path.join(download_dir, file_name)

        assert os.path.exists(file_path), f"[실패] PPT 파일이 존재하지 않습니다: {file_path}"
        assert os.path.getsize(file_path) > 0, f"[실패] PPT 파일 크기가 0입니다: {file_path}"

        logger.info(f"[검증 성공] 다운로드된 PPT 파일 확인: {file_path}")

        return file_name
# ----------------------------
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

    def click_stop_generation_button(self, timeout=30):
        """PPT 생성 중단 버튼을 클릭합니다."""
        short_wait = WebDriverWait(self.driver, timeout)

        # 1. 중단 아이콘이 화면에 보일 때까지 기다림
        stop_icon = short_wait.until(EC.visibility_of_element_located(self.STOP_GENERATION_ICON))
        
        # 2. 아이콘을 감싸는 실제 button 찾기
        stop_button = self.driver.execute_script("return arguments[0].closest('button');", stop_icon)

        self.driver.execute_script("arguments[0].click();", stop_button)

    def wait_for_stopped_message(self, timeout=30):
        """PPT 생성 중단 메시지가 노출될 때까지 대기합니다."""
        expected_message = "요청에 의해 답변 생성을 중지했습니다."
        short_wait = WebDriverWait(self.driver, timeout)

        return short_wait.until(
            lambda driver: expected_message
            if expected_message in driver.find_element(By.TAG_NAME, "body").text
            else False
        )

    def click_tool_list_breadcrumb(self):
        """상단 breadcrumb의 도구 목록을 클릭해 도구 목록 페이지로 이동합니다."""
        tool_list_link = self.wait.until(EC.element_to_be_clickable(self.TOOL_LIST_BREADCRUMB))

        self.driver.execute_script("arguments[0].click();", tool_list_link)

        self.wait.until(EC.url_contains("/ai-helpy-chat/tools"))



    # 입력값 초기화
    def clear_and_enter_text(self, locator, text=""):
        """입력칸의 기존 내용을 지우고 새 텍스트를 입력합니다."""
        element = self.wait.until(EC.element_to_be_clickable(locator))

        element.click()
        element.clear()
        element.send_keys(Keys.CONTROL, "a")
        element.send_keys(Keys.BACKSPACE)

        if text != "":
            element.send_keys(str(text))

        element.send_keys(Keys.TAB)

    def clear_ppt_form(self):
        """PPT 생성 페이지의 입력값을 초기화하고 심층조사 모드를 비활성화합니다."""
        self.clear_and_enter_text(self.PPT_TOPIC_INPUT)
        self.clear_and_enter_text(self.PPT_INSTRUCTION_INPUT)
        self.clear_and_enter_text(self.SLIDES_COUNT_INPUT)
        self.clear_and_enter_text(self.SECTION_COUNT_INPUT)

        self.turn_off_deep_research_mode()