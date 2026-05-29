"""
회원가입 페이지의 UI 요소와 액션을 정의한 클래스
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException, StaleElementReferenceException
from selenium.webdriver.common.keys import Keys
from .base_page import BasePage


class SIPage(BasePage):
    """회원가입 화면 조작 및 검증 클래스"""

    SIGNUP_URL = (
        "https://accounts.elice.io/accounts/signup/form"
        "?continue_to=https%3A%2F%2Fqaproject-temp.app.elice.io%2Fai-helpy-chat"
        "&lang=ko-KR&org=qaproject"
    )

    # --- 버튼 Locators ---
    CREATE_BUTTON         = (By.CSS_SELECTOR, "button[type='button'].MuiButton-root")  # 이메일로 가입하기 버튼
    CREATE_ACCOUNT_BUTTON = (By.CSS_SELECTOR, "button[form='signup-form']")            # 회원가입 버튼
    LOGIN_LINK            = (By.CSS_SELECTOR, "a[href*='/accounts/signin']")           # 로그인 링크

    # --- 입력 필드 Locators ---
    EMAIL_INPUT    = (By.CSS_SELECTOR, "input[name='loginId']")
    PASSWORD_INPUT = (By.CSS_SELECTOR, "input[name='password']")
    NAME_INPUT     = (By.CSS_SELECTOR, "input[name='fullname']")

    # --- 약관 동의 Locators ---
    ALL_CHECKBOXES = (By.CSS_SELECTOR, "input[type='checkbox']")

    # --- 오류 메시지 / 툴팁 Locators ---
    ERROR_MESSAGE      = (By.CSS_SELECTOR, "p.Mui-error")
    PASSWORD_INFO_ICON = (By.CSS_SELECTOR, "[data-testid='circle-infoIcon']")
    TOOLTIP_BOX        = (By.CSS_SELECTOR, "div[role='tooltip']")
    ALERT_MESSAGE      = (By.CSS_SELECTOR, "span[role='alert']")

    def __init__(self, driver):
        super().__init__(driver)

    # --- 페이지 이동 ---
    def open(self):
        """회원가입 페이지로 이동"""
        self.driver.get(self.SIGNUP_URL)

    # --- 입력 액션 ---
    def enter_email(self, email):
        """이메일 입력"""
        self.enter_text(self.EMAIL_INPUT, email)

    def enter_password(self, password):
        """비밀번호 입력"""
        self.enter_text(self.PASSWORD_INPUT, password)

    def enter_name(self, name):
        """이름 입력"""
        self.enter_text(self.NAME_INPUT, name)

    def clear_field_with_keyboard(self, locator):
        """키보드로 필드 전체 삭제 (React 이벤트 트리거용)"""
        element = self.wait.until(EC.visibility_of_element_located(locator))
        element.send_keys(Keys.CONTROL + 'a', Keys.BACK_SPACE)

    # --- 약관 동의 액션 ---
    def check_all_terms(self):
        """모든 약관 체크박스 동의 (JS 클릭 방식)"""
        checkboxes = self.driver.find_elements(*self.ALL_CHECKBOXES)
        for cb in checkboxes:
            if not cb.is_selected():
                self.driver.execute_script("arguments[0].click();", cb)

    def uncheck_age_checkbox(self):
        """[14세 이상] 체크박스 해제"""
        checkboxes = self.driver.find_elements(*self.ALL_CHECKBOXES)
        age_cb = checkboxes[1]  # 14세 이상은 인덱스 1번
        if age_cb.is_selected():
            self.driver.execute_script("arguments[0].click();", age_cb)

    # --- 버튼 클릭 액션 ---
    def click_SI_button(self):
        """회원가입 초기 버튼 클릭 (이메일로 가입하기)"""
        self.click(self.CREATE_BUTTON)

    def click_create_account(self):
        """[회원가입] 버튼 클릭 (가려짐 방지 - JS 클릭)"""
        button = self.wait.until(EC.element_to_be_clickable(self.CREATE_ACCOUNT_BUTTON))
        self.driver.execute_script("arguments[0].scrollIntoView(true);", button)
        self.driver.execute_script("arguments[0].click();", button)

    def click_login_link(self):
        """로그인 링크 클릭 (StaleElement 재시도 포함)"""
        for _ in range(3):
            try:
                element = self.wait.until(
                    EC.presence_of_element_located(self.LOGIN_LINK)
                )
                element.click()
                return
            except StaleElementReferenceException:
                continue
        raise StaleElementReferenceException("로그인 링크를 클릭하는데 실패했습니다.")
    
    # --- 상태 확인 (검증용) ---
    def is_signup_successful(self):
        """회원가입 성공 후 메인 페이지 진입 여부 확인"""
        try:
            WebDriverWait(self.driver, 30).until(  # ← 10초 → 30초로 늘리기
                EC.url_contains("qaproject-temp.app.elice.io/ai-helpy-chat")
            )
            return True
        except TimeoutException:
            return False
    
    def is_on_login_page(self):
        """로그인 페이지로 이동했는지 URL 기반 확인"""
        try:
            self.wait.until(EC.url_contains("signin"))
            return True
        except TimeoutException:
            return False

    def get_error_message(self):
        """오류 메시지 텍스트 반환 (첫 번째 에러, StaleElement 재시도 포함)"""
        for _ in range(3):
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
        WebDriverWait(self.driver, timeout).until(
            lambda d: any(
                expected_text in el.text
                for el in d.find_elements(*self.ERROR_MESSAGE)
                if el.text.strip()
            )
        )
        return self.get_all_error_messages()

    def wait_for_no_error(self, timeout=5):
        """오류 메시지가 사라질 때까지 대기"""
        WebDriverWait(self.driver, timeout).until(
            lambda d: len(d.find_elements(*self.ERROR_MESSAGE)) == 0
        )

    def get_alert_message(self):
        """알림 메시지 반환 (span[role='alert'])"""
        element = self.wait.until(EC.visibility_of_element_located(self.ALERT_MESSAGE))
        return element.text

    def get_email_input_value(self):
        """이메일 입력란의 현재 값 반환"""
        element = self.wait.until(EC.visibility_of_element_located(self.EMAIL_INPUT))
        return element.get_attribute("value")

    def is_create_account_button_enabled(self):
        """[회원가입] 버튼 활성화 여부 반환"""
        button = self.wait.until(EC.presence_of_element_located(self.CREATE_ACCOUNT_BUTTON))
        return button.is_enabled()

    def get_submit_button_text(self):
        """회원가입 제출 버튼의 현재 텍스트 반환"""
        button = self.wait.until(EC.visibility_of_element_located(self.CREATE_ACCOUNT_BUTTON))
        return button.text

    def get_field_validation_message(self, locator):
        """브라우저 기본 유효성 검사 토스트 메시지 반환"""
        element = self.driver.find_element(*locator)
        return self.driver.execute_script("return arguments[0].validationMessage;", element)

    # --- 툴팁 액션 ---
    def hover_password_info_icon(self):
        """비밀번호 ⓘ 아이콘에 마우스 커서 올리기"""
        icon = self.wait.until(EC.visibility_of_element_located(self.PASSWORD_INFO_ICON))
        ActionChains(self.driver).move_to_element(icon).perform()

    def get_tooltip_text(self):
        """툴팁 박스 텍스트 반환"""
        tooltip = self.wait.until(EC.visibility_of_element_located(self.TOOLTIP_BOX))
        return tooltip.text
