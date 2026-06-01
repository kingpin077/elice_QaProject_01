"""
회원가입 기능 테스트 스크립트.
"""

import pytest
import logging
import allure
from pages.si_page import SIPage
from pages.ad_page import AdPage
from pages.li_page import LIPage
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC

logger = logging.getLogger(__name__)

# --- Fixture ---
@pytest.fixture
def si_page(driver):
    """회원가입 페이지 픽스처 - 페이지 이동 및 초기 버튼 클릭 포함"""
    page = SIPage(driver)
    page.open()
    page.click_SI_button()
    return page

@pytest.fixture(autouse=False)
def ensure_account_withdrawn(driver, test_data):
    """테스트 전 계정이 탈퇴 상태인지 확인하고 가입된 상태면 탈퇴 처리"""

    li_page = LIPage(driver)
    
    # 로그인 시도
    li_page.open()
    li_page.enter_id(test_data["signup_test_id"])
    li_page.enter_password(test_data["valid_password"])
    li_page.click_login()
    
    # 로그인 성공 시 탈퇴 처리
    if li_page.is_login_successful():
        ad_page = AdPage(driver)
        ad_page.delete_account(test_data["signup_test_id"])
        logger.info("[사전 정리] signup_test_id 계정 탈퇴 완료")
    else:
        logger.info("[사전 정리] signup_test_id 계정 이미 탈퇴 상태")
    
    # 탈퇴 후 회원가입 페이지로 이동
    from pages.si_page import SIPage
    si_page = SIPage(driver)
    si_page.open()
    si_page.click_SI_button()
    
    yield

@allure.feature("회원가입")
class TestSignup:
    """회원가입 검증 테스트"""

    # ---------------------------------------------------------------------------------
    @allure.story("회원가입 및 탈퇴")
    @pytest.mark.smoke
    @allure.title("[SI-001, SI-002] 회원가입 및 회원탈퇴 테스트")
    @allure.description("""
        유효한 정보로 회원가입 후 즉시 탈퇴 시
        정상적으로 가입되고 탈퇴 후 로그인 페이지로 이동해야 한다.
    """)
    def test_SI_001_002_signup_and_withdraw(self, driver, test_data, ensure_account_withdrawn):
        # SI-001: 회원가입
        si_page = SIPage(driver)
        si_page.enter_email(test_data["signup_test_id"])
        si_page.enter_password(test_data["valid_password"])
        si_page.enter_name(test_data["valid_name"])
        si_page.check_all_terms()
        si_page.click_create_account()

        assert si_page.is_signup_successful(), \
            f"[BUG] 회원가입 후 메인 페이지 이동에 실패했습니다. 현재 URL: {driver.current_url}"
        logger.info(f"[SI-001] 가입 이메일: {test_data['signup_test_id']}")
        logger.info(f"[SI-001] 이동된 URL: {driver.current_url}")

        # SI-002: 회원탈퇴
        ad_page = AdPage(driver)
        ad_page.delete_account(test_data["signup_test_id"])

        assert ad_page.is_withdraw_successful(), \
            f"[BUG] 회원탈퇴 후 로그인 페이지 이동에 실패했습니다. 현재 URL: {driver.current_url}"
        logger.info(f"[SI-002] 회원탈퇴 완료: {test_data['signup_test_id']}")

    # ---------------------------------------------------------------------------------
    @allure.story("회원탈퇴 취소")
    @allure.title("[SI-003] 회원탈퇴 취소 테스트")
    @allure.description("""
        탈퇴하기 버튼 클릭 후 취소 버튼 클릭 시
        입력란이 사라지고 초기 탈퇴하기 버튼 상태로 돌아와야 한다.
    """)
    def test_SI_003_withdraw_cancel(self, logged_in_driver):

        ad_page = AdPage(logged_in_driver)
        ad_page.navigate_to_account_settings()
        ad_page.click(ad_page.WITHDRAW_BUTTON)
        ad_page.click_cancel()

        assert ad_page.is_withdraw_cancelled(), \
            "[BUG] 취소 버튼 클릭 후 초기 탈퇴하기 버튼 상태로 돌아가지 않았습니다."
        logger.info("[SI-003] 회원탈퇴 취소 후 초기 상태 복귀 확인")

    # ---------------------------------------------------------------------------------
    @allure.story("이메일 검사")
    @pytest.mark.smoke
    @allure.title("[SI-004] 이메일 유효성 완전 검사")
    @allure.description("""
        이메일 형식이 완성되지 않는 동안 실시간으로 
        '이메일 주소가 올바르지 않습니다.' 오류 메시지가 출력되어야 한다.
    """)
    def test_SI_004_invalid_email_format(self, driver, si_page):

        email_field = si_page.wait.until(
            EC.visibility_of_element_located(si_page.EMAIL_INPUT)
        )

        # 1단계: @ 앞 파트만 입력 (미완성)
        email_field.send_keys("test.123")
        si_page.click(si_page.PASSWORD_INPUT)
        error_messages = si_page.wait_for_error_containing("올바르지 않")
        assert any("올바르지 않" in msg for msg in error_messages), \
            f"[BUG] @ 앞 파트만 입력 시 오류 메시지가 출력되지 않았습니다. 실제: {error_messages}"
        logger.info(f"[SI-004] 1단계 오류 메시지: {error_messages}")

        # 2단계: @ 추가 (미완성)
        email_field.send_keys("@")
        error_messages = si_page.get_all_error_messages()
        assert any("올바르지 않" in msg for msg in error_messages), \
            f"[BUG] '@' 입력 후에도 오류 메시지가 유지되어야 합니다. 실제: {error_messages}"
        logger.info(f"[SI-004] 2단계 오류 메시지: {error_messages}")

        # 3단계: .뒤에 없는 도메인 추가 (미완성)
        email_field.send_keys("example")
        error_messages = si_page.get_all_error_messages()
        assert any("올바르지 않" in msg for msg in error_messages), \
            f"[BUG] .뒤에 없는 도메인 입력 후에도 오류 메시지가 유지되어야 합니다. 실제: {error_messages}"
        logger.info(f"[SI-004] 3단계 오류 메시지: {error_messages}")

        # 4단계: 완성된 이메일(xxx@xxx.xxx) → 오류 사라져야 함
        email_field.send_keys(".com")
        si_page.wait_for_no_error()
        assert len(driver.find_elements(*si_page.ERROR_MESSAGE)) == 0, \
            "[BUG] 완성된 이메일 입력 후 오류 메시지가 사라지지 않았습니다."
        logger.info("[SI-004] 4단계: xxx@xxx.xxx 형식 오류 메시지 정상 제거")

        # 5단계: test.user@mail.co.kr (.영문.영문 형식)
        si_page.open()
        si_page.click_SI_button()
        email_field = driver.find_element(*si_page.EMAIL_INPUT)
        email_field.send_keys("test.user@mail.co.kr")
        si_page.wait_for_no_error()
        assert len(driver.find_elements(*si_page.ERROR_MESSAGE)) == 0, \
            "[BUG] 완성된 이메일(xxx@xxx.xx.xx) 입력 후 오류 메시지가 사라지지 않았습니다."
        logger.info("[SI-004] 5단계: xxx@xxx.xx.xx 형식 오류 메시지 정상 제거")

    # ---------------------------------------------------------------------------------
    @allure.story("이메일 검사")
    @pytest.mark.smoke
    @allure.title("[SI-005] 가입한 이메일 중복 검사")
    @allure.description("""
        이미 가입된 계정과 동일한 이메일 입력 시
        '이미 가입된 이메일 주소입니다.' 오류 메시지가 출력되어야 한다.
    """)
    def test_SI_005_duplicate_email(self, driver, si_page, test_data):

        si_page.enter_email(test_data["valid_id"])
        si_page.enter_name("")  # 다른 필드 클릭으로 오류 메시지 불러오기

        error_messages = si_page.wait_for_error_containing("이미 가입")
        assert any("이미 가입" in msg for msg in error_messages), \
            f"[BUG] 중복 이메일 오류 메시지가 출력되지 않았습니다. 실제 메시지: {error_messages}"
        logger.info(f"[SI-005] 출력된 오류 메시지 목록: {error_messages}")

    # ---------------------------------------------------------------------------------
    @allure.story("이메일 검사")
    @pytest.mark.smoke
    @allure.title("[SI-006] 이메일 공백 입력 검사")
    @allure.description(""" 
        케이스 1: '@' 앞뒤 공백 입력 → 공백 관련 오류 메시지 출력
        케이스 2: 이메일 앞뒤 공백 입력 → 자동으로 공백 제거 후 정상 처리
    """)
    def test_SI_006_email_whitespace(self, driver, si_page, test_data):

        # 케이스 1: '@' 앞뒤 공백
        si_page.enter_email("test @ example.com")
        si_page.enter_password(test_data["valid_password"])
        si_page.enter_name(test_data["valid_name"])
        si_page.check_all_terms()
        si_page.click_create_account()

        msg = si_page.get_field_validation_message(si_page.EMAIL_INPUT)
        assert "기호가 포함되면 안됩니다" in msg, \
            f"[BUG] '@' 앞뒤 공백 오류 토스트 메시지가 출력되지 않았습니다. 실제: {msg}"
        logger.info(f"[SI-006] 케이스 1 토스트 메시지: {msg}")

        # 케이스 2: 앞뒤 공백 자동 제거
        si_page.open()
        si_page.click_SI_button()
        si_page.enter_email("  qa_testuser@mailtest.com  ")
        actual_value = si_page.get_email_input_value()
        assert actual_value == actual_value.strip(), \
            f"[BUG] 이메일 앞뒤 공백이 자동으로 제거되지 않았습니다. 실제 값: '{actual_value}'"
        logger.info(f"[SI-006] 케이스 2 공백 제거 후 값: '{actual_value}'")

    # ---------------------------------------------------------------------------------
    @allure.story("회원가입 필수 필드")
    @pytest.mark.smoke
    @allure.title("[SI-007] 회원가입 필수 입력 필드 누락 검증")
    @allure.description("""
        이메일, 비밀번호, 이름 필드 중 하나라도 입력하지 않으면
        해당 필드에 '이 입력란을 작성하세요' 토스트 메시지가 출력되어야 한다.
    """)
    @pytest.mark.parametrize("fill_email, fill_password, fill_name, check_locator_attr, description", [
        (False, True,  True,  "EMAIL_INPUT",    "이메일 미입력"),
        (True,  False, True,  "PASSWORD_INPUT", "비밀번호 미입력"),
        (True,  True,  False, "NAME_INPUT",     "이름 미입력"),
    ])
    def test_SI_007_required_field_missing(self, driver, si_page, test_data,
                                           fill_email, fill_password, fill_name,
                                           check_locator_attr, description):

        if fill_email:
            si_page.enter_email(test_data["test_id"])
        if fill_password:
            si_page.enter_password(test_data["valid_password"])
        if fill_name:
            si_page.enter_name(test_data["valid_name"])
        si_page.check_all_terms()
        si_page.click_create_account()

        locator = getattr(si_page, check_locator_attr)
        msg = si_page.get_field_validation_message(locator)
        assert "작성하세요" in msg or len(msg) > 0, \
            f"[BUG] [{description}] 메시지가 없습니다. 실제: {msg}"
        logger.info(f"[SI-007] {description} 메시지: {msg}")

    # ---------------------------------------------------------------------------------
    @pytest.mark.smoke
    @allure.story("회원가입 비밀번호")
    @allure.title("[SI-008] 회원가입 비밀번호 유효성 확인")
    @allure.description("""
        8자 미만 또는 영문/숫자/특수문자 조합이 아닌 비밀번호 입력 시
        가입 버튼이 비활성화되거나 오류 메시지가 출력되어야 한다.
        정상 비밀번호 입력 시 가입 버튼이 활성화되어야 한다.
    """)

    @pytest.mark.parametrize("password, description", [
        ("Ab1!",      "8자 미만 (영문/숫자/특수문자 포함)"),
        ("12345678!", "8자 이상 영문 미포함 (숫자/특수문자)"),
        ("Abcdefg!",  "8자 이상 숫자 미포함 (영문/특수문자)"),
        ("Abcdefg1",  "8자 이상 특수문자 미포함 (영문/숫자)"),
        ("Test123!@#", None),  # 정상 비밀번호 → 버튼 활성화 확인
    ])
    def test_SI_008_invalid_password(self, driver, si_page, test_data, password, description):

        si_page.enter_email(test_data["test_id"])
        si_page.enter_password(password)
        si_page.enter_name(test_data["valid_name"])
        si_page.check_all_terms()

        is_enabled = si_page.is_create_account_button_enabled()

        # 정상 비밀번호 케이스
        if description is None:
            assert is_enabled, \
                "[BUG] 정상 비밀번호 입력 시 가입 버튼이 활성화되어야 합니다."
            logger.info("[SI-008] 정상 비밀번호 → 가입 버튼 활성화 (정상)")
            return

        # 유효하지 않은 비밀번호 케이스
        if is_enabled:
            si_page.click_create_account()
            error_msg = si_page.get_error_message()
            assert error_msg and len(error_msg.strip()) > 0, \
                f"[BUG] [{description}] 오류 메시지가 출력되지 않았습니다."
            logger.info(f"[SI-008] {description} → 오류 메시지: {error_msg}")
        else:
            logger.info(f"[SI-008] {description} → 가입 버튼 비활성화 (정상)")

    # ---------------------------------------------------------------------------------
    @pytest.mark.smoke
    @allure.story("회원가입 필수 필드")
    @allure.title("[SI-009] 필수 약관 동의 확인")
    @allure.description("""
        필수 약관에 동의하지 않은 채 [회원가입] 버튼이 비활성화 상태여야 한다.
    """)
    def test_SI_009_terms_not_agreed(self, driver, si_page, test_data):
        """
        [SI-009] 필수 약관동의 확인
        필수 약관에 동의하지 않은 채 [회원가입] 버튼이 비활성화 상태여야 한다.
        """
        si_page.enter_email(test_data["test_id"])
        si_page.enter_password(test_data["valid_password"])
        si_page.enter_name(test_data["valid_name"])

        assert not si_page.is_create_account_button_enabled(), \
            "[BUG] 약관 미동의 상태에서 [회원가입] 버튼이 활성화되어 있습니다."
        logger.info("[SI-009] 약관 미동의 시 가입 버튼 비활성화 확인 (정상)")

    # ---------------------------------------------------------------------------------
    @pytest.mark.smoke
    @allure.story("회원가입 필수 필드")
    @allure.title("[SI-010] 연령 미달 시 보호자 인증 전환 확인")
    @allure.description("""
        14세 미만의 사용자가 [14세 이상] 항목을 체크 해제할 경우
        하단 버튼이 [회원가입] → [보호자 인증하기]으로 변경되어야 한다.
    """)
    def test_SI_010_minor_guardian_button(self, driver, si_page, test_data):
        
        si_page.enter_email(test_data["test_id"])
        si_page.enter_password(test_data["valid_password"])
        si_page.enter_name(test_data["valid_name"])
        si_page.check_all_terms()
        si_page.uncheck_age_checkbox()

        button_text = si_page.get_submit_button_text()
        assert button_text == "보호자 인증하기", \
            f"[BUG] 14세 미만 선택 시 버튼 텍스트가 변경되지 않았습니다. 실제 텍스트: {button_text}"
        logger.info(f"[SI-010] 버튼 텍스트 변경 확인: {button_text}")

    # ---------------------------------------------------------------------------------
    @allure.title("[SI-011] 비밀번호 특수문자 가이드(툴팁) 노출 확인")
    @allure.description("""
        비밀번호 입력란 아래 ⓘ 아이콘에 마우스 커서를 올렸을 때
        사용 가능한 특수문자 목록이 포함된 툴팁 박스가 노출되어야 한다.
    """)
    @allure.story("회원가입 비밀번호")
    def test_SI_011_password_tooltip(self, driver, si_page):

        si_page.hover_password_info_icon()

        tooltip_text = si_page.get_tooltip_text()
        assert tooltip_text and len(tooltip_text.strip()) > 0, \
            "[BUG] 툴팁 박스가 노출되지 않았거나 내용이 비어있습니다."
        logger.info(f"[SI-011] 툴팁 내용: {tooltip_text}")

    # ---------------------------------------------------------------------------------
    @allure.title("[SI-012] 이름 빈칸 테스트")
    @allure.description("""
        이름 입력칸에서 아무 문자열이나 썼다가 지웠을 시
        '이름을 입력해주세요.' 알림창이 노출되어야 한다.
    """)
    @allure.story("회원가입 필수 필드")
    def test_SI_012_name_empty(self, driver, si_page, test_data):

        si_page.enter_name("아무거나")
        si_page.clear_field_with_keyboard(si_page.NAME_INPUT)
        si_page.enter_email(test_data["test_id"])  # blur 유도

        error_messages = si_page.wait_for_error_containing("이름")
        assert any("이름" in msg for msg in error_messages), \
            f"[BUG] 이름 미입력 오류 메시지가 출력되지 않았습니다. 실제 메시지: {error_messages}"
        logger.info(f"[SI-012] 출력된 오류 메시지 목록: {error_messages}")

    # ---------------------------------------------------------------------------------
    @allure.title("[SI-013] 이메일 대문자 입력")
    @allure.description("""
        이메일 입력칸에 대문자를 입력하면 자동으로 소문자로 변환되어야 한다.
    """)
    @allure.story("이메일 검사")
    def test_SI_013_email_uppercase_auto_convert(self, driver, si_page):

        si_page.enter_email("TESTUSER@EXAMPLE.COM")

        actual_value = si_page.get_email_input_value()
        assert actual_value == actual_value.lower(), \
            f"[BUG] 이메일이 소문자로 변환되지 않았습니다. 실제 값: {actual_value}"
        logger.info(f"[SI-013] 변환된 이메일 값: {actual_value}")

    # ---------------------------------------------------------------------------------
    @allure.title("[SI-014] 로그인 버튼 이동 확인")
    @allure.description("""
        회원가입 페이지의 로그인 링크 클릭 시 로그인 페이지로 이동해야 한다.
    """)
    @allure.story("회원가입")
    def test_SI_014_login_link_navigation(self, driver, si_page):

        si_page.click_login_link()

        assert si_page.is_on_login_page(), \
            f"[BUG] 로그인 링크 클릭 후 로그인 페이지로 이동하지 않았습니다. 현재 URL: {driver.current_url}"
        logger.info(f"[SI-014] 이동된 URL: {driver.current_url}")

    # ---------------------------------------------------------------------------------
    @allure.title("[SI-015] 입력필드 최대 길이 테스트(이메일)")
    @allure.description("""
        이메일 입력칸에 최대 길이를 초과하는 문자열을 입력하면
        길이 관련 오류 메시지가 표시되어야 한다.
    """)
    @pytest.mark.xfail(reason="이메일 최대 길이 초과 시 길이 관련 오류 메시지 출력을 안 함", strict=True)
    @allure.story("이메일 검사")
    def test_SI_015_email_max_length(self, driver, test_data):
        si_page = SIPage(driver)
        long_email = "a" * 490 + "@test.com"
        accidentally_signed_up = False

        try:
            si_page.open()
            si_page.click_SI_button()
            si_page.enter_email(long_email)
            si_page.enter_password(test_data["valid_password"])
            si_page.enter_name(test_data["valid_name"])
            si_page.check_all_terms()
            si_page.click_create_account()

            if si_page.is_signup_successful():
                accidentally_signed_up = True  # ← 먼저 True 설정
                pytest.fail("[BUG] 이메일 500자 초과 시 가입이 성공했습니다.")

            actual_msg = si_page.get_alert_message()
            assert "길이" in actual_msg, \
                f"[BUG] 이메일 500자 초과 시 길이 안내 메시지가 출력되지 않았습니다."
            logger.info(f"[SI-015] 이메일 길이 초과 메시지: {actual_msg}")

        except (AssertionError, TimeoutException):
            raise
        finally:
            if accidentally_signed_up:
                try:
                    AdPage(driver).delete_account(long_email)
                    logger.warning("[SI-015] 이메일 케이스 - 의도치 않은 가입 → 회원탈퇴 완료")
                except Exception as e:
                    logger.error(f"[SI-015] 이메일 케이스 - 회원탈퇴 실패: {e}")

    # ---------------------------------------------------------------------------------
    @allure.title("[SI-015] 입력필드 최대 길이 테스트(비밀번호)")
    @allure.description("""
        비밀번호 입력칸에 최대 길이를 초과하는 문자열을 입력하면
        길이 관련 오류 메시지가 표시되어야 한다.
    """)
    @allure.story("회원기입 비밀번호")
    @pytest.mark.xfail(reason="비밀번호 최대 길이 초과 시 회원 가입이 되는 문제", strict=True)
    def test_SI_015_password_max_length(self, driver, test_data):
        si_page = SIPage(driver)
        long_password = "A1!" + "a" * 497
        accidentally_signed_up = False

        try:
            si_page.open()
            si_page.click_SI_button()
            si_page.enter_email(test_data["test_id"])
            si_page.enter_password(long_password)
            si_page.enter_name(test_data["valid_name"])
            si_page.check_all_terms()
            si_page.click_create_account()

            if si_page.is_signup_successful():
                accidentally_signed_up = True  # ← 먼저 True 설정
                pytest.fail("[BUG] 비밀번호 500자 초과 시 가입이 성공했습니다.")

            actual_msg = si_page.get_alert_message()
            assert "길이" in actual_msg, \
                f"[BUG] 비밀번호 500자 초과 시 길이 안내 메시지가 출력되지 않았습니다."
            logger.info(f"[SI-015] 비밀번호 길이 초과 메시지: {actual_msg}")

        except (AssertionError, TimeoutException):
            raise
        finally:
            if accidentally_signed_up:
                try:
                    AdPage(driver).delete_account(test_data["test_id"])
                    logger.warning("[SI-015] 비밀번호 케이스 - 의도치 않은 가입 → 회원탈퇴 완료")
                except Exception as e:
                    logger.error(f"[SI-015] 비밀번호 케이스 - 회원탈퇴 실패: {e}")

    # ---------------------------------------------------------------------------------
    @allure.title("[SI-015] 입력필드 최대 길이 테스트(이름)")
    @allure.description("""
        이름 입력칸에 최대 길이를 초과하는 문자열을 입력하면
        길이 관련 오류 메시지가 표시되어야 한다.
    """)
    @allure.story("회원가입 필수 필드")
    @pytest.mark.xfail(reason="이름 최대 길이 초과 시 길이 관련 오류 메시지 출력을 안 함", strict=True)
    def test_SI_015_name_max_length(self, driver, test_data):
        si_page = SIPage(driver)
        long_name = "테" * 500
        accidentally_signed_up = False

        try:
            si_page.open()
            si_page.click_SI_button()
            si_page.enter_email(test_data["test_id"])
            si_page.enter_password(test_data["valid_password"])
            si_page.enter_name(long_name)
            si_page.check_all_terms()
            si_page.click_create_account()

            if si_page.is_signup_successful():
                accidentally_signed_up = True  # ← 먼저 True 설정
                pytest.fail("[BUG] 이름 500자 초과 시 가입이 성공했습니다.")

            actual_msg = si_page.get_alert_message()
            assert "길이" in actual_msg, \
                f"[BUG] 이름 500자 초과 시 길이 안내 메시지가 출력되지 않았습니다."
            logger.info(f"[SI-015] 이름 길이 초과 메시지: {actual_msg}")

        except (AssertionError, TimeoutException):
            raise
        finally:
            if accidentally_signed_up:
                try:
                    AdPage(driver).delete_account(test_data["test_id"])
                    logger.warning("[SI-015] 이름 케이스 - 의도치 않은 가입 → 회원탈퇴 완료")
                except Exception as e:
                    logger.error(f"[SI-015] 이름 케이스 - 회원탈퇴 실패: {e}")
                    