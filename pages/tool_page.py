"""
도구 목록 페이지 및 도구 상세 페이지의 UI 요소와 액션을 정의한 Page Object Model 클래스.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException
from .base_page import BasePage


class ToolPage(BasePage):
    """AI Helpy Chat 도구 목록 및 도구 사용 화면 조작 클래스"""

    # 도구 목록 페이지 Locators
    TOOLS_PAGE_TITLE = (By.XPATH, "//h2[contains(text(), '도구 목록')]")
    # 도구 상세 페이지 Locators (채팅 인터페이스와 동일한 구조 사용)
    TOOL_INPUT = (By.CSS_SELECTOR, "textarea[name='input']")
    # SVG 태그 특성을 고려한 XPATH 로케이터 적용
    SEND_BUTTON = (By.XPATH, "//button[.//*[local-name()='svg' and @data-testid='arrow-upIcon']]")
    # AI 생성이 완료된(data-status='complete') 응답 요소
    TOOL_RESPONSE = (By.CSS_SELECTOR, "div.elice-aichat__markdown[data-status='complete']")

    # 퀴즈 생성 도구 ID
    QUIZ_TOOL_ID = "98b00265-c2fb-43cc-8785-5330e18f8c28"

    # 퀴즈 생성 페이지 Locators
    BREADCRUMB_TOOLS = (By.XPATH, "//a[normalize-space()='도구 목록']")

    def __init__(self, driver, base_url):
        super().__init__(driver)
        self.base_url = base_url
        # AI 응답 생성은 10초 이상 걸릴 수 있으므로 별도 긴 타임아웃 설정
        self.long_wait = WebDriverWait(driver, 60)

    def open(self):
        """도구 목록 페이지로 직접 이동"""
        self.driver.get(f"{self.base_url}/ai-helpy-chat/tools")

    def open_quiz_tool(self):
        """퀴즈 생성 도구 페이지로 직접 이동"""
        self.driver.get(f"{self.base_url}/ai-helpy-chat/tools/{self.QUIZ_TOOL_ID}")

    def click_breadcrumb_tools(self):
        """브레드크럼의 '도구 목록' 링크 클릭"""
        self.click(self.BREADCRUMB_TOOLS)

    def is_tools_page_loaded(self):
        """도구 목록 페이지가 정상적으로 로드되었는지 확인"""
        try:
            self.wait.until(EC.visibility_of_element_located(self.TOOLS_PAGE_TITLE))
            return True
        except TimeoutException:
            return False

    def click_tool_by_ident(self, tool_ident):
        """data-ai-tool-ident 속성으로 특정 도구 카드를 찾아 클릭"""
        locator = (By.XPATH, f"//svg[@data-ai-tool-ident='{tool_ident}']/ancestor::a")
        self.click(locator)

    def click_tool_by_name(self, tool_name):
        """도구 이름 텍스트로 특정 도구 카드를 찾아 클릭"""
        locator = (By.XPATH, f"//p[contains(@class,'css-to37at') and normalize-space(text())='{tool_name}']/ancestor::a")
        self.click(locator)

    def enter_input(self, text):
        """도구 입력창에 주제 또는 내용을 입력"""
        self.enter_text(self.TOOL_INPUT, text)

    def send(self):
        """전송 버튼을 클릭하여 도구를 실행"""
        self.click(self.SEND_BUTTON)

    def wait_for_response(self):
        """
        AI 응답이 완전히 생성될 때까지 대기(최대 60초) 후 텍스트를 반환.
        스트리밍 생성 완료(data-status='complete') 상태를 기다림.
        """
        response_element = self.long_wait.until(
            EC.visibility_of_element_located(self.TOOL_RESPONSE)
        )
        return response_element.text
