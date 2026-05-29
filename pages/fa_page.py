"""
비밀번호 찾기(Find Account) 페이지의 UI 요소와 액션을 정의한 Page Object Model 클래스.
"""
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from .base_page import BasePage


class FAPage(BasePage):
    # ==========================================
    # [UI 요소 Locators]
    # ==========================================

    # --- 진입 ---
    FORGOT_PASSWORD_LINK = (By.CSS_SELECTOR, "a[href*='/accounts/recover/password/find']")

    # --- 탭 전환 ---
    SWITCH_TO_EMAIL_TAB = (By.CSS_SELECTOR, "button[value='email']")
    SWITCH_TO_PHONE_TAB = (By.CSS_SELECTOR, "button[value='phone']")

    # --- 입력 필드 ---
    EMAIL_INPUT = (By.CSS_SELECTOR, "input[name='to'][autocomplete='email']")
    PHONE_INPUT = (By.CSS_SELECTOR, "input[name='to'][autocomplete='tel']")
    VERIFICATION_CODE_INPUT = (By.CSS_SELECTOR, "input.MuiInputBase-input.MuiOutlinedInput-input")
    NEW_PASSWORD_INPUT = (By.CSS_SELECTOR, "input[name='newPassword']")

    # --- 버튼 / 링크 ---
    SUBMIT_SEND_BTN = (By.CSS_SELECTOR, "form button[type='submit']")
    RESET_SUBMIT_BTN = (By.CSS_SELECTOR, "form button[type='submit']")  # 동일 셀렉터, 화면 전환 후 재사용
    ALREADY_HAVE_CODE_LINK = (By.CSS_SELECTOR, "a[href*='/accounts/recover/password/reset']")
    GO_TO_LOGIN_LINK = (By.CSS_SELECTOR, "a[href*='/accounts/signin']")

    # --- 에러 메시지 ---
    # ⚠️ 원본 오타 수정: "p.MuiFormHelperText-root Mui-error" → 클래스 두 개를 모두 점(.)으로 연결
    ERROR_HELPER_TEXT = (By.CSS_SELECTOR, "p.MuiFormHelperText-root.Mui-error")


    # ==========================================
    # [비즈니스 액션 메서드]
    # ==========================================

    def open(self):
        """
        fixture에서 이미 비밀번호 찾기 페이지 진입을 보장하므로,
        테스트 코드의 fa_page.open() 호출 시 현재 페이지 상태를 유지합니다.
        필요 시 아래 주석을 해제하여 직접 URL로 이동하도록 변경하세요.
        """
        # self.driver.get(f"{self.base_url}/accounts/recover/password/find")
        pass

    def click_forgot_password(self):
        """'비밀번호를 잊어버리셨나요?' 링크 클릭"""
        self.click(self.FORGOT_PASSWORD_LINK)

    def is_verification_step_visible(self) -> bool:
        """인증코드 입력 화면으로 전환됐는지 확인"""
        try:
            self.wait.until(EC.visibility_of_element_located(self.VERIFICATION_CODE_INPUT))
            return True
        except:
            return False

    def switch_to_email_finding(self):
        """'이메일로 찾기' 탭 전환"""
        self.click(self.SWITCH_TO_EMAIL_TAB)

    def switch_to_phone_finding(self):
        """'휴대폰 번호로 찾기' 탭 전환"""
        self.click(self.SWITCH_TO_PHONE_TAB)

    def enter_email(self, email: str):
        """이메일 입력란에 텍스트 입력"""
        self.enter_text(self.EMAIL_INPUT, email)

    def enter_phone_number(self, phone_number: str):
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

    def is_send_btn_enabled(self) -> bool:
        """발송 버튼 활성화 여부 반환"""
        btn = self.wait.until(EC.presence_of_element_located(self.SUBMIT_SEND_BTN))
        return btn.is_enabled()

    def get_error_message_text(self) -> str:
        """에러 헬퍼 텍스트가 화면에 나타날 때까지 대기 후 텍스트 반환"""
        element = self.wait.until(EC.visibility_of_element_located(self.ERROR_HELPER_TEXT))
        return element.text.strip()

    def enter_verification_code(self, code: str):
        """인증 코드 입력 — clickable 대기 후 입력 (화면 전환 직후 렌더링 대응)"""
        element = self.wait.until(EC.element_to_be_clickable(self.VERIFICATION_CODE_INPUT))
        element.clear()
        element.send_keys(code)

    def enter_new_password(self, password: str):
        """새 비밀번호 입력 — clickable 대기 후 clear → send_keys"""
        element = self.wait.until(EC.element_to_be_clickable(self.NEW_PASSWORD_INPUT))
        element.clear()
        element.send_keys(password)

    def click_reset_password_submit(self):
        """비밀번호 재설정 제출 버튼 클릭"""
        self.click(self.RESET_SUBMIT_BTN)