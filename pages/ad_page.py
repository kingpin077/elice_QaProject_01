"""
회원탈퇴 페이지의 UI 요소와 액션을 정의한 Page Object Model 클래스.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from .base_page import BasePage


class AdPage(BasePage):
    """회원탈퇴 프로세스 처리 클래스"""

    # --- Locators ---
    AVATAR_BUTTON       = (By.CSS_SELECTOR, "button.MuiAvatar-root")
    ACCOUNT_MANAGE_LINK = (By.CSS_SELECTOR, "a[href*='accounts.elice.io']")
    WITHDRAW_BUTTON     = (By.CSS_SELECTOR, "button.MuiButton-outlinedError")         # 1단계: 탈퇴하기 (outlined)
    DELETE_EMAIL_INPUT  = (By.CSS_SELECTOR, "input[name='email']")                     # 이메일 입력
    WITHDRAW_SUBMIT     = (By.CSS_SELECTOR, "button[type='submit'].MuiButton-containedError")  # 2단계: 탈퇴하기 (filled)
    CANCEL_BUTTON       = (By.CSS_SELECTOR, "button.MuiButton-containedInherit")       # 취소 버튼

    def __init__(self, driver):
        super().__init__(driver)

    # --- 페이지 이동 ---
    def navigate_to_account_settings(self):
        """계정 관리 페이지로 이동 (공통 메서드)"""
        self.wait.until(EC.element_to_be_clickable(self.AVATAR_BUTTON))
        self.click(self.AVATAR_BUTTON)
        self.click(self.ACCOUNT_MANAGE_LINK)
        # 새 탭으로 전환
        self.driver.switch_to.window(self.driver.window_handles[-1])
        self.wait.until(EC.url_contains("accounts.elice.io/members/account"))

    # --- 액션 ---
    def delete_account(self, email):
        """회원탈퇴 전체 프로세스 실행"""
        # 1. 계정 관리 페이지로 이동
        self.navigate_to_account_settings()

        # 2. 탈퇴하기 버튼 클릭 (1단계 - outlined 버튼)
        self.click(self.WITHDRAW_BUTTON)

        # 3. 이메일 입력 (Delete {이메일} 형식)
        self.enter_text(self.DELETE_EMAIL_INPUT, f"Delete {email}")

        # 4. 탈퇴하기 제출 버튼 활성화 대기 후 클릭 (2단계 - filled 버튼)
        self.wait.until(EC.element_to_be_clickable(self.WITHDRAW_SUBMIT))
        self.click(self.WITHDRAW_SUBMIT)

    def click_cancel(self):
        """탈퇴하기 취소 버튼 클릭"""
        self.click(self.CANCEL_BUTTON)

    # --- 상태 확인 ---
    def is_withdraw_successful(self):
        """탈퇴 완료 여부 확인 (로그인 페이지로 이동됐는지 URL 확인)"""
        try:
            self.wait.until(EC.url_contains("signin/me"))
            return True
        except TimeoutException:
            return False

    def is_withdraw_cancelled(self):
        """취소 후 탈퇴하기 버튼 초기 상태로 돌아왔는지 확인"""
        try:
            self.wait.until(EC.visibility_of_element_located(self.WITHDRAW_BUTTON))
            return True
        except TimeoutException:
            return False
