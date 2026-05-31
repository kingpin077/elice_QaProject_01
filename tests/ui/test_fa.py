import sys
import os
import pytest
import time
import allure
from selenium.webdriver.support import expected_conditions as EC

current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)
sys.path.append(os.path.dirname(current_dir))

from pages.fa_page import FAPage


@pytest.fixture
def fa_page(driver, base_url):
    """비밀번호 찾기(Find Account) 첫 화면까지 완전히 진입을 보장하는 픽스처"""
    page = FAPage(driver)
    driver.get(base_url)
    page.wait.until(EC.element_to_be_clickable(FAPage.FORGOT_PASSWORD_LINK))
    page.click_forgot_password()
    page.wait.until(EC.visibility_of_element_located(FAPage.EMAIL_INPUT))
    return page

@allure.feature("비밀번호 찾기")
class TestFindAccount:
    # --- [ 테스트 케이스 시작 ] ---

    @pytest.mark.smoke
    @allure.story("이메일로 찾기")
    @allure.title("FA-001: 가입한 이메일로 찾기 (반자동)")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_fa_001_email_success(fa_page):
        """FA-001: 가입한 이메일로 찾기 - 이메일 입력 및 발송까지 자동, 이후 수동 확인"""
        with allure.step("가입된 이메일 입력"):
            fa_page.enter_email("qa5team2-05@elicer.com")
        with allure.step("인증메일 발송 버튼 클릭"):
            fa_page.wait.until(EC.element_to_be_clickable(FAPage.SUBMIT_SEND_BTN))
            fa_page.click_send_button()
        with allure.step("인증코드 입력 화면으로 전환 확인"):
            assert fa_page.is_verification_step_visible(), \
                "인증코드 입력 화면으로 전환되지 않음 — 발송 실패 가능성"


    @pytest.mark.smoke
    @allure.story("이메일로 찾기")
    @allure.title("FA-002: 이메일 유효성 검사")
    @allure.severity(allure.severity_level.NORMAL)
    def test_fa_002_email_validation(fa_page):
        """FA-002: 이메일 유효성 검사"""
        with allure.step("잘못된 형식의 이메일 입력"):
            fa_page.enter_email("invalid_email_format")
        with allure.step("에러 메시지 및 버튼 비활성화 확인"):
            assert fa_page.get_error_message_text() == "Invalid email format."
            assert not fa_page.is_send_btn_enabled()


    @pytest.mark.smoke
    @allure.story("이메일로 찾기")
    @allure.title("FA-003: 가입하지 않은 이메일 입력")
    @allure.severity(allure.severity_level.NORMAL)
    def test_fa_003_unregistered_email(fa_page):
        """FA-003: 가입하지 않은 이메일 입력"""
        with allure.step("미가입 이메일 입력"):
            fa_page.enter_email("not_found_user@elice.io")
        with allure.step("인증메일 발송 버튼 클릭"):
            fa_page.wait.until(EC.element_to_be_clickable(FAPage.SUBMIT_SEND_BTN))
            fa_page.click_send_button()
        with allure.step("버튼 비활성화 및 에러 메시지 확인"):
            assert not fa_page.is_send_btn_enabled()
            assert fa_page.get_error_message_text() == "This email is not signed up."


    @pytest.mark.smoke
    @allure.story("휴대폰으로 찾기")
    @allure.title("FA-004: 휴대폰 번호로 찾기 (반자동)")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_fa_004_phone_success(fa_page):
        """FA-004: 휴대폰 번호로 찾기 (정상 케이스) - 번호 입력 및 발송까지 자동, 이후 수동 확인"""
        with allure.step("휴대폰 번호로 찾기 탭 전환"):
            fa_page.switch_to_phone_finding()
            fa_page.wait.until(EC.visibility_of_element_located(FAPage.PHONE_INPUT))
        with allure.step("가입된 휴대폰 번호 입력"):
            fa_page.enter_phone_number("01012345678")
        with allure.step("인증문자 발송 버튼 클릭"):
            fa_page.wait.until(EC.element_to_be_clickable(FAPage.SUBMIT_SEND_BTN))
            fa_page.click_send_button()
        with allure.step("인증코드 입력 화면으로 전환 확인"):
            assert fa_page.is_verification_step_visible(), \
                "인증코드 입력 화면으로 전환되지 않음 — 발송 실패 가능성"


    @allure.story("휴대폰으로 찾기")
    @allure.title("FA-005: 휴대폰 번호로 찾기 (인증 코드 만료)")
    @allure.severity(allure.severity_level.NORMAL)
    def test_fa_005_phone_timeout(fa_page):
        """FA-005: 휴대폰 번호로 찾기 (인증 코드 만료)"""
        with allure.step("휴대폰 번호로 찾기 탭 전환"):
            fa_page.switch_to_phone_finding()
            fa_page.wait.until(EC.visibility_of_element_located(FAPage.PHONE_INPUT))
        with allure.step("가입된 휴대폰 번호 입력 및 발송"):
            fa_page.enter_phone_number("01012345678")
            fa_page.wait.until(EC.element_to_be_clickable(FAPage.SUBMIT_SEND_BTN))
            fa_page.click_send_button()
        with allure.step("인증 만료까지 3분 대기"):
            time.sleep(180)
        with allure.step("만료 에러 메시지 확인"):
            assert fa_page.get_error_message_text() == \
                "The verification code has expired. Please request again."


    @pytest.mark.smoke
    @allure.story("휴대폰으로 찾기")
    @allure.title("FA-006: 휴대폰 번호로 찾기 (가입되지 않은 번호)")
    @allure.severity(allure.severity_level.NORMAL)
    def test_fa_006_unregistered_phone(fa_page):
        """FA-006: 휴대폰 번호로 찾기(가입되지 않은 번호)"""
        with allure.step("휴대폰 번호로 찾기 탭 전환"):
            fa_page.switch_to_phone_finding()
            fa_page.wait.until(EC.visibility_of_element_located(FAPage.PHONE_INPUT))
        with allure.step("미가입 번호 입력 및 발송"):
            fa_page.enter_phone_number("01099998888")
            fa_page.wait.until(EC.element_to_be_clickable(FAPage.SUBMIT_SEND_BTN))
            fa_page.click_send_button()
        with allure.step("에러 메시지 확인"):
            assert fa_page.get_error_message_text() == \
                "This number is not verified. Try to find via email."


    @pytest.mark.smoke
    @allure.story("휴대폰으로 찾기")
    @allure.title("FA-007: 휴대폰 번호 유효성 검사")
    @allure.severity(allure.severity_level.NORMAL)
    def test_fa_007_phone_validation(fa_page):
        """FA-007: 휴대폰 번호 유효성 검사"""
        with allure.step("휴대폰 번호로 찾기 탭 전환"):
            fa_page.switch_to_phone_finding()
            fa_page.wait.until(EC.visibility_of_element_located(FAPage.PHONE_INPUT))
        with allure.step("잘못된 형식의 번호 입력"):
            fa_page.enter_phone_number("1234")
        with allure.step("에러 메시지 확인"):
            assert fa_page.get_error_message_text() == "Invalid number format."


    # def test_fa_008_already_has_valid_code(fa_page):
    #     """FA-008: 이미 인증 코드를 받으셨나요?(맞는 인증 코드) — 수동 진행"""
    #     """유효한 인증코드가 있어야 하는 관계로 수동으로 진행합니다"""


    @pytest.mark.smoke
    @allure.story("이미 인증 코드 보유")
    @allure.title("FA-009: 이미 인증 코드를 받으셨나요? (틀린 인증 코드)")
    @allure.severity(allure.severity_level.NORMAL)
    def test_fa_009_already_has_invalid_code(fa_page):
        """FA-009: 이미 인증 코드를 받으셨나요?(틀린 인증 코드)"""
        with allure.step("'이미 인증 코드를 받으셨나요?' 링크 클릭"):
            fa_page.click_already_have_code()
            fa_page.wait.until(EC.visibility_of_element_located(FAPage.VERIFICATION_CODE_INPUT))
        with allure.step("틀린 인증코드 입력"):
            fa_page.enter_verification_code("000000")
        with allure.step("새 비밀번호 입력"):
            fa_page.wait.until(EC.visibility_of_element_located(FAPage.NEW_PASSWORD_INPUT))
            fa_page.enter_new_password("EliceReset123!")
        with allure.step("재설정 버튼 클릭"):
            fa_page.wait.until(EC.element_to_be_clickable(FAPage.RESET_SUBMIT_BTN))
            fa_page.click_reset_password_submit()
        with allure.step("에러 메시지 확인"):
            expected_msg = "The verification code is invalid. Please check the issued code again."
            assert fa_page.get_error_message_text() == expected_msg


    @pytest.mark.smoke
    @allure.story("페이지 이동")
    @allure.title("FA-010: 로그인 페이지로 가기")
    @allure.severity(allure.severity_level.MINOR)
    def test_fa_010_go_back_to_login(fa_page):
        """FA-010: 로그인 페이지로 가기"""
        with allure.step("'로그인 페이지로 가기' 클릭"):
            fa_page.click_go_to_login()
        with allure.step("로그인 페이지 URL 확인"):
            fa_page.wait.until(EC.url_contains("/accounts/signin"))
            assert "/accounts/signin" in fa_page.driver.current_url