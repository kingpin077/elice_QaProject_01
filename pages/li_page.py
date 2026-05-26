"""
로그인 페이지의 UI 요소와 액션 클래스.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException, StaleElementReferenceException
from selenium.webdriver.common.keys import Keys
from .base_page import BasePage


class LIPage(BasePage):
    """로그인 화면 조작 및 검증 클래스"""

    SIGNIN_URL = (
        "https://accounts.elice.io/accounts/signin/me"
        "?continue_to=https%3A%2F%2Fqaproject.elice.io%2Fai-helpy-chat"
        "&lang=ko-KR&org=qaproject"
    )

    # --- 입력 필드 Locators -------------------------------------------------
    LOGIN_ID_INPUT = (By.CSS_SELECTOR, "input[name='loginId']")   # 이메일 입력
    PASSWORD_INPUT = (By.CSS_SELECTOR, "input[name='password']")  # 비밀번호 입력

    # --- 버튼 Locators -------------------------------------------------
    LOGIN_BUTTON    = (By.CSS_SELECTOR, "button[type='submit']")                     # 로그인 버튼
    PASSWORD_TOGGLE = (By.CSS_SELECTOR, "[data-testid='VisibilityOffOutlinedIcon']") # 비밀번호 표시/숨김 토글

    # --- 오류 메시지 Locators -------------------------------------------------
    ERROR_MESSAGE = (By.CLASS_NAME, "Mui-error")  # 인라인 오류 메시지

    def __init__(self, driver):
        super().__init__(driver)

    # --- 페이지 이동 -------------------------------------------------
    def open(self):
        """로그인 페이지로 이동"""
        self.driver.get(self.SIGNIN_URL)

    # --- 입력 액션 -------------------------------------------------
    def enter_id(self, login_id):
        """이메일(ID) 입력"""
        self.enter_text(self.LOGIN_ID_INPUT, login_id)

    def enter_password(self, password):
        """비밀번호 입력"""
        self.enter_text(self.PASSWORD_INPUT, password)

    def click_login(self):
        """로그인 버튼 클릭"""
        self.click(self.LOGIN_BUTTON)

    def login(self, login_id, password):
        """이메일과 비밀번호 입력 후 로그인 버튼 클릭"""
        self.enter_id(login_id)
        self.enter_password(password)
        self.click_login()

    def toggle_password_visibility(self):
        """비밀번호 표시/숨김 토글 버튼 클릭"""
        self.click(self.PASSWORD_TOGGLE)

    def clear_field_with_keyboard(self, locator):
        """키보드로 필드 전체 삭제 (React 이벤트 트리거용)"""
        element = self.wait.until(EC.visibility_of_element_located(locator))
        element.send_keys(Keys.CONTROL + 'a', Keys.BACK_SPACE)

    # --- 상태 확인 (검증용) -------------------------------------------------
    def get_password_input_type(self):
        """비밀번호 입력 필드의 type 속성 반환 ('password' 또는 'text')"""
        element = self.wait.until(EC.presence_of_element_located(self.PASSWORD_INPUT))
        return element.get_attribute("type")

    def is_login_successful(self):
        """로그인 성공 후 메인 페이지 URL 진입 여부 확인"""
        try:
            self.wait.until(EC.url_contains("qaproject.elice.io/ai-helpy-chat"))
            return True
        except TimeoutException:
            return False

    def get_error_message(self):
        """오류 메시지 텍스트 반환 (StaleElement 재시도 포함)"""
        for attempt in range(3):
            try:
                element = self.wait.until(EC.visibility_of_element_located(self.ERROR_MESSAGE))
                return element.text
            except StaleElementReferenceException:
                continue
        raise StaleElementReferenceException("오류 메시지 요소를 가져오는데 실패했습니다.")

    def get_all_error_messages(self):
        """페이지 내 모든 오류 메시지를 리스트로 반환"""
        self.wait.until(EC.presence_of_element_located(self.ERROR_MESSAGE))
        elements = self.driver.find_elements(*self.ERROR_MESSAGE)
        return [el.text for el in elements if el.text.strip()]

    def wait_for_error_containing(self, expected_text, timeout=10):
        """특정 텍스트를 포함한 오류 메시지가 나타날 때까지 대기 후 전체 에러 목록 반환"""
        try:
            WebDriverWait(self.driver, timeout).until(
                lambda d: any(
                    expected_text in el.text
                    for el in d.find_elements(*self.ERROR_MESSAGE)
                )
            )
            return self.get_all_error_messages()
        except TimeoutException:
            raise TimeoutException(
                f"'{expected_text}' 오류 메시지가 {timeout}초 내에 나타나지 않았습니다."
            )

    def get_field_validation_message(self, locator):
        """브라우저 기본 유효성 검사 토스트 메시지 반환 (HTML5 native validation)"""
        element = self.driver.find_element(*locator)
        return self.driver.execute_script("return arguments[0].validationMessage;", element)

    def wait_for_error_containing_any(self, expected_texts, timeout=10):
        """여러 텍스트 중 하나라도 포함한 오류 메시지가 나타날 때까지 대기"""
        try:
            WebDriverWait(self.driver, timeout).until(
                lambda d: any(
                    any(text in el.text for text in expected_texts)
                    for el in d.find_elements(*self.ERROR_MESSAGE)
                )
            )
            return self.get_all_error_messages()
        except TimeoutException:
            raise TimeoutException(
                f"{expected_texts} 중 하나의 오류 메시지가 {timeout}초 내에 나타나지 않았습니다."
            )

    def wait_for_no_error(self, timeout=5):
        """오류 메시지가 사라질 때까지 대기"""
        WebDriverWait(self.driver, timeout).until(
            lambda d: len(d.find_elements(*self.ERROR_MESSAGE)) == 0
        )
