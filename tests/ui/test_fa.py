import sys
import os
import pytest
import time
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By

current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)
sys.path.append(os.path.dirname(current_dir))

from pages.fa_page import FAPage


@pytest.fixture
def fa_page(driver, base_url):
    """비밀번호 찾기(Find Account) 첫 화면까지 완전히 진입을 보장하는 픽스처"""
    page = FAPage(driver)
    driver.get(base_url)

    # 메인 페이지 로딩 대기 — 비밀번호 찾기 링크가 클릭 가능할 때까지
    page.wait.until(EC.element_to_be_clickable(FAPage.FORGOT_PASSWORD_LINK))
    page.click_forgot_password()

    # 비밀번호 찾기 페이지 전환 대기 — 이메일 입력 필드가 나타날 때까지
    page.wait.until(EC.visibility_of_element_located(FAPage.EMAIL_INPUT))
    return page


# --- [ 테스트 케이스 시작 ] ---

def test_fa_001_email_success(fa_page):
    """FA-001: 가입한 이메일로 찾기 - 이메일 입력 및 발송까지 자동, 이후 수동 확인"""
    fa_page.enter_email("qa5team2-05@elicer.com")
    fa_page.wait.until(EC.element_to_be_clickable(FAPage.SUBMIT_SEND_BTN))
    fa_page.click_send_button()

    assert fa_page.is_verification_step_visible(), \
        "인증코드 입력 화면으로 전환되지 않음 — 발송 실패 가능성"


def test_fa_002_email_validation(fa_page):
    """FA-002: 이메일 유효성 검사"""
    fa_page.enter_email("invalid_email_format")

    assert fa_page.get_error_message_text() == "Invalid email format."
    assert not fa_page.is_send_btn_enabled()


def test_fa_003_unregistered_email(fa_page):
    """FA-003: 가입하지 않은 이메일 입력"""
    fa_page.enter_email("not_found_user@elice.io")
    fa_page.wait.until(EC.element_to_be_clickable(FAPage.SUBMIT_SEND_BTN))
    fa_page.click_send_button()

    assert fa_page.get_error_message_text() == "This email is not signed up."
    assert not fa_page.is_send_btn_enabled()


def test_fa_004_phone_success(fa_page):
    """FA-004: 휴대폰 번호로 찾기 (정상 케이스) - 번호 입력 및 발송까지 자동, 이후 수동 확인"""
    fa_page.switch_to_phone_finding()
    fa_page.wait.until(EC.visibility_of_element_located(FAPage.PHONE_INPUT))
    fa_page.enter_phone_number("01012345678")
    fa_page.wait.until(EC.element_to_be_clickable(FAPage.SUBMIT_SEND_BTN))
    fa_page.click_send_button()

    assert fa_page.is_verification_step_visible(), \
        "인증코드 입력 화면으로 전환되지 않음 — 발송 실패 가능성"


def test_fa_005_phone_timeout(fa_page):
    """FA-005: 휴대폰 번호로 찾기 (인증 코드 만료)"""
    fa_page.switch_to_phone_finding()
    fa_page.wait.until(EC.visibility_of_element_located(FAPage.PHONE_INPUT))
    fa_page.enter_phone_number("01012345678")
    fa_page.click_send_button()
    time.sleep(180)  # ⚠️ 만료 타이머 대기 — wait으로 대체 불가, 유지

    assert fa_page.get_error_message_text() == "The verification code has expired. Please request again."


def test_fa_006_unregistered_phone(fa_page):
    """FA-006: 휴대폰 번호로 찾기(가입되지 않은 번호)"""
    fa_page.switch_to_phone_finding()
    fa_page.wait.until(EC.visibility_of_element_located(FAPage.PHONE_INPUT))
    fa_page.enter_phone_number("01099998888")
    fa_page.wait.until(EC.element_to_be_clickable(FAPage.SUBMIT_SEND_BTN))
    fa_page.click_send_button()

    assert fa_page.get_error_message_text() == "This number is not verified. Try to find via email."


def test_fa_007_phone_validation(fa_page):
    """FA-007: 휴대폰 번호 유효성 검사"""
    fa_page.switch_to_phone_finding()
    fa_page.wait.until(EC.visibility_of_element_located(FAPage.PHONE_INPUT))
    fa_page.enter_phone_number("1234")

    assert fa_page.get_error_message_text() == "Invalid number format."


# def test_fa_008_already_has_valid_code(fa_page):
#     """FA-008: 이미 인증 코드를 받으셨나요?(맞는 인증 코드)"""
#     """유효한 인증코드가 있어야 하는 관계로 수동으로 진행합니다"""


def test_fa_009_already_has_invalid_code(fa_page):
    """FA-009: 이미 인증 코드를 받으셨나요?(틀린 인증 코드)"""
    fa_page.click_already_have_code()
    fa_page.wait.until(EC.visibility_of_element_located(FAPage.VERIFICATION_CODE_INPUT))

    fa_page.enter_verification_code("000000")
    fa_page.wait.until(EC.visibility_of_element_located(FAPage.NEW_PASSWORD_INPUT))
    fa_page.enter_new_password("EliceReset123!")
    fa_page.wait.until(EC.element_to_be_clickable(FAPage.RESET_SUBMIT_BTN))
    fa_page.click_reset_password_submit()

    expected_msg = "The verification code is invalid. Please check the issued code again."
    assert fa_page.get_error_message_text() == expected_msg


def test_fa_010_go_back_to_login(fa_page):
    """FA-010: 로그인 페이지로 가기"""
    fa_page.click_go_to_login()
    fa_page.wait.until(EC.url_contains("/accounts/signin"))

    assert "/accounts/signin" in fa_page.driver.current_url