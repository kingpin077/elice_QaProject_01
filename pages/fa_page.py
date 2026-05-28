"""
비밀번호 찾기(Find Account) 페이지의 UI 요소와 액션을 정의한 Page Object Model 클래스.
"""
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from .base_page import BasePage  # 💡 프로젝트 스타일에 맞게 상대 임포트로 변경

class FAPage(BasePage):
    # ==========================================
    # [UI 요소 Locators]
    # ==========================================
    FORGOT_PASSWORD_LINK = (By.CSS_SELECTOR, "a[href*='/accounts/recover/password/find']") 
    SWITCH_TO_EMAIL_TAB = (By.CSS_SELECTOR, "button[value='email']") 
    SWITCH_TO_PHONE_TAB = (By.CSS_SELECTOR, "button[value='phone']") 
    EMAIL_INPUT = (By.CSS_SELECTOR, "input[name='to'][autocomplete='email']") 
    PHONE_INPUT = (By.CSS_SELECTOR, "input[name='to'][autocomplete='tel']") 
    SUBMIT_SEND_BTN = (By.CSS_SELECTOR, "form button[type='submit']")
    
    ALREADY_HAVE_CODE_LINK = (By.CSS_SELECTOR, "a[href*='/accounts/recover/password/reset']")
    GO_TO_LOGIN_LINK = (By.CSS_SELECTOR, "a[href*='/accounts/signin']")
    ERROR_HELPER_TEXT = (By.CSS_SELECTOR, "p.MuiFormHelperText-root Mui-error")

    VERIFICATION_CODE_INPUT = (By.CSS_SELECTOR, "input[name='code']")
    NEW_PASSWORD_INPUT = (By.CSS_SELECTOR, "input[name='newPassword']")
    RESET_SUBMIT_BTN = (By.CSS_SELECTOR, "form button[type='submit']")

    # ==========================================
    # [비즈니스 액션 메서드]
    # ==========================================
    def click_forgot_password(self):
        """'비밀번호를 잊어버리셨나요?' 링크 클릭"""
        self.click(self.FORGOT_PASSWORD_LINK)

    def switch_to_email_finding(self):
        """'이메일로 찾기' 탭 전환"""
        self.click(self.SWITCH_TO_EMAIL_TAB)

    def enter_email(self, email):
        """이메일 입력란에 텍스트 입력"""
        self.enter_text(self.EMAIL_INPUT, email)

    def switch_to_phone_finding(self):
        """'휴대폰 번호로 찾기' 탭 전환"""
        self.click(self.SWITCH_TO_PHONE_TAB)

    def enter_phone_number(self, phone_number):
        """휴대폰 번호 입력란에 텍스트 입력"""
        self.enter_text(self.PHONE_INPUT, phone_number)

    def click_send_button(self):
        """인증메일/인증코드 발송 버튼 클릭"""
        self.click(self.SUBMIT_SEND_BTN)

    def click_already_have_code(self):
        """'이미 인증 코드를 받으셨나요?' 링크 클릭"""
        self.click(self.ALREADY_HAVE_CODE_LINK)

    def click_go_to_login(self):
        """'로그인 페이지로 가기' 링크 클릭"""
        self.click(self.GO_TO_LOGIN_LINK)

    def is_send_btn_enabled(self):
        """발송 버튼 활성화 여부 확인"""
        btn = self.wait.until(lambda d: d.find_element(*self.SUBMIT_SEND_BTN))
        return btn.is_enabled()

    def get_error_message_text(self):
        # 엘리먼트가 화면에 보이고 텍스트가 생길 때까지 명시적 대기
        element = self.wait.until(EC.visibility_of_element_located(self.ERROR_HELPER_TEXT))
        return element.text

    def enter_verification_code(self, code):
        """인증 코드 입력"""
        self.enter_text(self.VERIFICATION_CODE_INPUT, code)

    def enter_new_password(self, password):
        # visibility 대신 element_to_be_clickable 등을 사용하여 안정성 확보
        element = self.wait.until(EC.element_to_be_clickable(self.NEW_PASSWORD_INPUT))
        element.clear()
        element.send_keys(password)

    def click_reset_password_submit(self):
        """비밀번호 재설정 버튼 클릭 완료"""
        self.click(self.RESET_SUBMIT_BTN)