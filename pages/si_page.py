"""
회원가입 페이지의 UI 요소와 액션을 정의한 클래스
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, StaleElementReferenceException
from selenium.webdriver.common.keys import Keys
from .base_page import BasePage


class SIPage(BasePage):
    """회원가입 화면 조작 및 검증 클래스"""

    SIGNUP_URL = (
        "https://accounts.elice.io/accounts/signup/form"
        "?continue_to=https%3A%2F%2Fqaproject.elice.io%2Fai-helpy-chat"
        "&lang=ko-KR&org=qaproject"
    )
    CREATE_BUTTON = (By.CSS_SELECTOR, "button[type='button'].MuiButton-root") # 처음 접속하고 이메일로 가입하기 버튼
    # --- 입력 필드 Locators -------------------------------------------------
    EMAIL_INPUT    = (By.CSS_SELECTOR, "input[name='loginId']")       # 이메일 입력
    PASSWORD_INPUT = (By.CSS_SELECTOR, "input[name='password']")    # 비밀번호 입력
    NAME_INPUT     = (By.CSS_SELECTOR, "input[name='fullname']")        #이름 입력

    # --- 버튼 / 링크 Locators -------------------------------------------------
    CREATE_ACCOUNT_BUTTON  = (By.CSS_SELECTOR, "button[form='signup-form']") #회원가입 버튼
    LOGIN_LINK             = (By.CSS_SELECTOR, "a[href*='/accounts/signin']")  # 로그인 링크

    # --- 약관 동의 Locators -------------------------------------------------
    ALL_CHECKBOXES  = (By.CSS_SELECTOR, "input[type='checkbox']") #약관 

    # --- 오류 메시지 / 툴팁 Locators -------------------------------------------------
    ERROR_MESSAGE        = (By.CSS_SELECTOR, "p.Mui-error")           #오류 메세지
    PASSWORD_INFO_ICON   = (By.CSS_SELECTOR, "[data-testid='circle-infoIcon']") #비밀번호 특수문자 가이드 ⓘ 아이콘
    TOOLTIP_BOX          = (By.CSS_SELECTOR, "div[role='tooltip']")          #비밀번호 툴팁
    ALERT_MESSAGE = (By.CSS_SELECTOR, "span[role='alert']") #알람 메세지

    def __init__(self, driver):
        super().__init__(driver)

    # --- 페이지 이동 -------------------------------------------------
    def open(self):
        """회원가입 페이지로 이동"""
        self.driver.get(self.SIGNUP_URL)

    def is_signup_successful(self):
        """회원가입 성공 후 메인 페이지 진입 여부 확인"""
        try:
            self.wait.until(EC.url_contains("qaproject.elice.io/ai-helpy-chat"))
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


    # --- 입력 액션 -------------------------------------------------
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

    # --- 약관 동의 액션 -------------------------------------------------
    def check_all_terms(self):
        """모든 약관 체크박스 동의 (JS 클릭 방식 적용)"""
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

    # --- 버튼 클릭 액션 -------------------------------------------------
    def click_SI_button(self):
        """회원가입 초기 버튼 클릭"""
        self.click(self.CREATE_BUTTON)
    
    def click_create_account(self):
        """[회원가입] 버튼 클릭"""
        self.click(self.CREATE_ACCOUNT_BUTTON)

    def click_login_link(self):
        """로그인 링크 클릭"""
        self.click(self.LOGIN_LINK)

    # --- 상태 확인 (검증용) -------------------------------------------------
    def get_error_message(self):
        """오류 메시지 텍스트 반환 (첫 번째 에러)"""
        for _ in range(3):  # 최대 3번 재시도
            try:
                element = self.wait.until(EC.visibility_of_element_located(self.ERROR_MESSAGE))
                return element.text
            except StaleElementReferenceException:
                continue
        raise StaleElementReferenceException("오류 메시지 요소를 가져오는데 실패했습니다.")

    def get_all_error_messages(self):
        """페이지 내 모든 오류 메시지를 리스트로 반환 (필드별 에러 구분용)"""
        self.wait.until(EC.presence_of_element_located(self.ERROR_MESSAGE))
        elements = self.driver.find_elements(*self.ERROR_MESSAGE)
        return [el.text for el in elements if el.text.strip()]

    def wait_for_error_containing(self, expected_text):
        """특정 텍스트를 포함한 오류 메시지가 나타날 때까지 대기 후 전체 에러 목록 반환"""
        self.wait.until(
            lambda d: any(
                expected_text in el.text
                for el in d.find_elements(*self.ERROR_MESSAGE)
                if el.text.strip()
            )
        )
        return self.get_all_error_messages()


        # import time
        #     timeout = 10
        #     start_time = time.time()

        #     while time.time() - start_time < timeout:
        #         elements = self.driver.find_elements(*self.ERROR_MESSAGE)
        #         for el in elements:
        #             if expected_text in el.text:
        #                 return self.get_all_error_messages()
        #         time.sleep(0.5)

        #     raise TimeoutException(f"'{expected_text}' 오류 메시지가 {timeout}초 내에 나타나지 않았습니다.")


    def get_alert_message(self):
        """get_all_error_messages외의 오류 알림 메시지 반환"""
        element = self.wait.until(EC.visibility_of_element_located(self.ALERT_MESSAGE))
        return element.text


    def get_email_input_value(self):
        """이메일 입력란의 현재 값 반환 (공백 제거·대소문자 변환 확인용)"""
        element = self.wait.until(EC.visibility_of_element_located(self.EMAIL_INPUT))
        return element.get_attribute("value")

    def is_create_account_button_enabled(self):
        """[회원가입] 버튼 활성화 여부 반환"""
        button = self.wait.until(EC.presence_of_element_located(self.CREATE_ACCOUNT_BUTTON))
        return button.is_enabled()

    def get_submit_button_text(self):
        """회원가입 제출 버튼의 현재 텍스트 반환 (버튼 상태 변경 확인용)"""
        button = self.wait.until(EC.visibility_of_element_located(self.CREATE_ACCOUNT_BUTTON))
        return button.text



    # --- 툴팁 액션 -------------------------------------------------
    def hover_password_info_icon(self):
        """비밀번호 ⓘ 아이콘에 마우스 커서 올리기"""
        icon = self.wait.until(EC.visibility_of_element_located(self.PASSWORD_INFO_ICON))
        ActionChains(self.driver).move_to_element(icon).perform()

    def get_tooltip_text(self):
        """툴팁 박스 텍스트 반환"""
        tooltip = self.wait.until(EC.visibility_of_element_located(self.TOOLTIP_BOX))
        return tooltip.text

    def get_field_validation_message(self, locator):
        """토스트 메세지 반환"""
        element = self.driver.find_element(*locator)
        return self.driver.execute_script("return arguments[0].validationMessage;", element)