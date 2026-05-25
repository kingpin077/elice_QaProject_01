"""
회원가입 기능 테스트 스크립트.
"""

import pytest
import logging
from pages.si_page import SIPage
from pages.ad_page import AdPage
from pages.li_page import LIPage
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC

logger = logging.getLogger(__name__)

# --- 테스트 공통 데이터 ---
VALID_EMAIL       = "qa_test.user@mailtest.com"    # 실제 가입되지 않은 테스트용 이메일
VALID_PASSWORD    = "Test123!@#"                   # 유효한 비밀번호
VALID_NAME        = "테스트유저"                   # 이름 필드 정상 입력
SIGNUP_TEST_EMAIL = "qa.signup.test@elicer.com"    # 회원가입/탈퇴 테스트 전용 계정


# --- Fixture ---
@pytest.fixture
def si_page(driver):
    """회원가입 페이지 픽스처 - 페이지 이동 및 초기 버튼 클릭 포함"""
    page = SIPage(driver)
    page.open()
    page.click_SI_button()
    return page


class TestSignup:
    """회원가입 검증 테스트"""

    # ---------------------------------------------------------------------------------
    def test_SI_001_signup_success(self, driver, si_page):
        """
        [SI-001] 회원가입 정상 통과 테스트
        유효한 정보 입력 후 회원가입 시도 시
        정상적으로 가입되고 메인 페이지로 이동해야 한다.
        ***주의: SI-002 회원탈퇴 테스트와 반드시 세트로 실행해야 함
        """

        si_page.enter_email(SIGNUP_TEST_EMAIL)
        si_page.enter_password(VALID_PASSWORD)
        si_page.enter_name(VALID_NAME)
        si_page.check_all_terms()
        si_page.click_create_account()

        assert si_page.is_signup_successful(), \
            f"[BUG] 회원가입 후 메인 페이지 이동에 실패했습니다. 현재 URL: {driver.current_url}"
        logger.info(f"[SI-001] 가입 이메일: {SIGNUP_TEST_EMAIL}")
        logger.info(f"[SI-001] 이동된 URL: {driver.current_url}")

    # ---------------------------------------------------------------------------------
    def test_SI_002_withdraw_account(self, driver):
        """
        [SI-002] 회원탈퇴 테스트
        가입된 계정으로 로그인 후 회원탈퇴 시
        정상적으로 탈퇴되고 로그인 페이지로 이동해야 한다.
        ***주의: SI-001 정상가입 테스트 이후 실행 필요
        """
        # SIGNUP_TEST_EMAIL 계정으로 로그인
        li_page = LIPage(driver)
        li_page.open()
        li_page.login(SIGNUP_TEST_EMAIL, VALID_PASSWORD)
        assert li_page.is_login_successful(), \
            f"[BUG] 로그인 실패. 현재 URL: {driver.current_url}"
        logger.info(f"[SI-002] 로그인 완료: {SIGNUP_TEST_EMAIL}")

        # 회원탈퇴 진행
        ad_page = AdPage(driver)
        ad_page.delete_account(SIGNUP_TEST_EMAIL)

        assert ad_page.is_withdraw_successful(), \
            f"[BUG] 회원탈퇴 후 로그인 페이지 이동에 실패했습니다. 현재 URL: {driver.current_url}"
        logger.info(f"[SI-002] 회원탈퇴 완료: {SIGNUP_TEST_EMAIL}")

    # ---------------------------------------------------------------------------------
    def test_SI_003_withdraw_cancel(self, logged_in_driver):
        """
        [SI-003] 회원탈퇴 취소 테스트
        탈퇴하기 버튼 클릭 후 취소 버튼 클릭 시
        입력란이 사라지고 초기 탈퇴하기 버튼 상태로 돌아와야 한다.
        """
        ad_page = AdPage(logged_in_driver)
        ad_page.navigate_to_account_settings()

        # 탈퇴하기 버튼 클릭 (1단계)
        ad_page.click(ad_page.WITHDRAW_BUTTON)

        # 취소 버튼 클릭
        ad_page.click_cancel()

        assert ad_page.is_withdraw_cancelled(), \
            "[BUG] 취소 버튼 클릭 후 초기 탈퇴하기 버튼 상태로 돌아가지 않았습니다."
        logger.info("[SI-003] 회원탈퇴 취소 후 초기 상태 복귀 확인")

    # ---------------------------------------------------------------------------------
    def test_SI_004_invalid_email_format(self, driver, si_page):
        """
        [SI-004] 이메일 유효성 완전 검사
        이메일 형식이 완성되지 않는 동안 실시간으로
        '이메일 주소가 올바르지 않습니다.' 오류 메시지가 출력되어야 한다.
        """
        email_field = driver.find_element(*si_page.EMAIL_INPUT)

        # 1단계: @ 앞 파트만 입력 (미완성)
        email_field.send_keys("test.123")
        si_page.click(si_page.PASSWORD_INPUT)  # blur 유도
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

        # 4단계: 완성된 이메일 입력 → 오류 메시지 사라져야 함
        email_field.send_keys(".com")
        si_page.wait_for_no_error()
        error_elements = driver.find_elements(*si_page.ERROR_MESSAGE)
        assert len(error_elements) == 0, \
            "[BUG] 완성된 이메일 입력 후 오류 메시지가 사라지지 않았습니다."
        logger.info("[SI-004] 4단계: xxx@xxx.xxx 형식 오류 메시지 정상 제거")

        # 5단계: test.user@mail.co.kr (.영문.영문 형식)
        si_page.open()
        si_page.click_SI_button()
        email_field = driver.find_element(*si_page.EMAIL_INPUT)
        email_field.send_keys("test.user@mail.co.kr")
        si_page.wait_for_no_error()
        error_elements = driver.find_elements(*si_page.ERROR_MESSAGE)
        assert len(error_elements) == 0, \
            "[BUG] 완성된 이메일(xxx@xxx.xx.xx) 입력 후 오류 메시지가 사라지지 않았습니다."
        logger.info("[SI-004] 5단계: xxx@xxx.xx.xx 형식 오류 메시지 정상 제거")

    # ---------------------------------------------------------------------------------
    def test_SI_005_duplicate_email(self, driver, test_user, si_page):
        """
        [SI-005] 가입한 이메일 중복 검사
        이미 가입된 계정과 동일한 이메일 입력 시
        '이미 가입된 이메일 주소입니다.' 오류 메시지가 출력되어야 한다.
        """
        si_page.enter_email("qa5team2-01@elicer.com")
        si_page.enter_name("")  # 다른 필드 클릭으로 오류 메시지 불러오기

        error_messages = si_page.wait_for_error_containing("이미 가입")
        assert any("이미 가입" in msg for msg in error_messages), \
            f"[BUG] 중복 이메일 오류 메시지가 출력되지 않았습니다. 실제 메시지: {error_messages}"
        logger.info(f"[SI-005] 출력된 오류 메시지 목록: {error_messages}")

    # ---------------------------------------------------------------------------------
    def test_SI_006_email_whitespace(self, driver, si_page):
        """
        [SI-006] 이메일 공백 체크
        케이스 1: '@' 앞뒤 공백 입력 → 공백 관련 오류 메시지 출력
        케이스 2: 이메일 앞뒤 공백 입력 → 자동으로 공백 제거 후 정상 처리
        """
        # 케이스 1: '@' 앞뒤 공백
        si_page.enter_email("test @ example.com")
        si_page.enter_password(VALID_PASSWORD)
        si_page.enter_name(VALID_NAME)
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
    def test_SI_007_required_field_missing(self, driver):
        """
        [SI-007] 회원가입 필수 입력 필드 누락 검증
        이메일, 비밀번호, 이름을 비웠을 시 각 필드에
        '이 입력란을 작성하세요' 토스트 메시지가 떠야한다.
        """
        si_page = SIPage(driver)

        # 이메일 미입력
        si_page.open()
        si_page.click_SI_button()
        si_page.enter_password(VALID_PASSWORD)
        si_page.enter_name(VALID_NAME)
        si_page.check_all_terms()
        si_page.click_create_account()
        msg = si_page.get_field_validation_message(si_page.EMAIL_INPUT)
        assert "작성하세요" in msg or len(msg) > 0, \
            f"[BUG] 이메일 미입력 메시지가 없습니다. 실제: {msg}"
        logger.info(f"[SI-007] 이메일 미입력 메시지: {msg}")

        # 비밀번호 미입력
        si_page.open()
        si_page.click_SI_button()
        si_page.enter_email(VALID_EMAIL)
        si_page.enter_name(VALID_NAME)
        si_page.check_all_terms()
        si_page.click_create_account()
        msg = si_page.get_field_validation_message(si_page.PASSWORD_INPUT)
        assert "작성하세요" in msg or len(msg) > 0, \
            f"[BUG] 비밀번호 미입력 메시지가 없습니다. 실제: {msg}"
        logger.info(f"[SI-007] 비밀번호 미입력 메시지: {msg}")

        # 이름 미입력
        si_page.open()
        si_page.click_SI_button()
        si_page.enter_email(VALID_EMAIL)
        si_page.enter_password(VALID_PASSWORD)
        si_page.check_all_terms()
        si_page.click_create_account()
        msg = si_page.get_field_validation_message(si_page.NAME_INPUT)
        assert "작성하세요" in msg or len(msg) > 0, \
            f"[BUG] 이름 미입력 메시지가 없습니다. 실제: {msg}"
        logger.info(f"[SI-007] 이름 미입력 메시지: {msg}")

    # ---------------------------------------------------------------------------------
    def test_SI_008_invalid_password(self, driver):
        """
        [SI-008] 회원가입 비밀번호 유효성 확인
        8자 미만 또는 영문/숫자/특수문자 조합이 아닌 비밀번호 입력 시
        가입 버튼이 비활성화되거나 오류 메시지가 출력되어야 한다.
        """
        si_page = SIPage(driver)

        test_cases = [
            ("Ab1!",      "8자 미만 (영문/숫자/특수문자 포함)"),
            ("12345678!", "8자 이상 영문 미포함 (숫자/특수문자)"),
            ("Abcdefg!",  "8자 이상 숫자 미포함 (영문/특수문자)"),
            ("Abcdefg1",  "8자 이상 특수문자 미포함 (영문/숫자)"),
        ]

        for password, description in test_cases:
            si_page.open()
            si_page.click_SI_button()
            si_page.enter_email(VALID_EMAIL)
            si_page.enter_password(password)
            si_page.enter_name(VALID_NAME)
            si_page.check_all_terms()

            is_enabled = si_page.is_create_account_button_enabled()
            if is_enabled:
                si_page.click_create_account()
                error_msg = si_page.get_error_message()
                assert error_msg and len(error_msg.strip()) > 0, \
                    f"[BUG] [{description}] 오류 메시지가 출력되지 않았습니다."
                logger.info(f"[SI-008] {description} → 오류 메시지: {error_msg}")
            else:
                logger.info(f"[SI-008] {description} → 가입 버튼 비활성화 (정상)")

        # 정상 비밀번호 → 버튼 활성화 확인
        si_page.open()
        si_page.click_SI_button()
        si_page.enter_email(VALID_EMAIL)
        si_page.enter_password("Test123!@#")
        si_page.enter_name(VALID_NAME)
        si_page.check_all_terms()

        assert si_page.is_create_account_button_enabled(), \
            "[BUG] 8자 이상 영문/숫자/특수문자 포함 비밀번호 입력 시 가입 버튼이 활성화되어야 합니다."
        logger.info("[SI-008] 정상 비밀번호 → 가입 버튼 활성화 (정상)")

    # ---------------------------------------------------------------------------------
    def test_SI_009_terms_not_agreed(self, driver, si_page):
        """
        [SI-009] 필수 약관동의 확인
        필수 약관에 동의하지 않은 채 [회원가입] 버튼이 비활성화 상태여야 한다.
        """
        si_page.enter_email(VALID_EMAIL)
        si_page.enter_password(VALID_PASSWORD)
        si_page.enter_name(VALID_NAME)

        assert not si_page.is_create_account_button_enabled(), \
            "[BUG] 약관 미동의 상태에서 [회원가입] 버튼이 활성화되어 있습니다."
        logger.info("[SI-009] 약관 미동의 시 가입 버튼 비활성화 확인 (정상)")

    # ---------------------------------------------------------------------------------
    def test_SI_010_minor_guardian_button(self, driver, si_page):
        """
        [SI-010] 연령 미달 시 보호자 인증 전환 확인
        [14세 이상] 항목만 체크 해제 시
        하단 버튼이 [회원가입] → [보호자 인증하기]으로 변경되어야 한다.
        """
        si_page.enter_email(VALID_EMAIL)
        si_page.enter_password(VALID_PASSWORD)
        si_page.enter_name(VALID_NAME)
        si_page.check_all_terms()
        si_page.uncheck_age_checkbox()

        button_text = si_page.get_submit_button_text()
        assert button_text == "보호자 인증하기", \
            f"[BUG] 14세 미만 선택 시 버튼 텍스트가 변경되지 않았습니다. 실제 텍스트: {button_text}"
        logger.info(f"[SI-010] 버튼 텍스트 변경 확인: {button_text}")

    # ---------------------------------------------------------------------------------
    def test_SI_011_password_tooltip(self, driver, si_page):
        """
        [SI-011] 비밀번호 특수문자 가이드(툴팁) 노출 확인
        비밀번호 입력란 아래 ⓘ 아이콘에 마우스 커서를 올렸을 때
        사용 가능한 특수문자 목록이 포함된 툴팁 박스가 노출되어야 한다.
        """
        si_page.hover_password_info_icon()

        tooltip_text = si_page.get_tooltip_text()
        assert tooltip_text and len(tooltip_text.strip()) > 0, \
            "[BUG] 툴팁 박스가 노출되지 않았거나 내용이 비어있습니다."
        logger.info(f"[SI-011] 툴팁 내용: {tooltip_text}")

    # ---------------------------------------------------------------------------------
    def test_SI_012_name_empty(self, driver, si_page):
        """
        [SI-012] 이름 빈칸 테스트
        이름 입력칸에서 아무 문자열이나 썼다가 지웠을 시
        '이름을 입력해주세요.' 알림창이 노출되어야 한다.
        """
        si_page.enter_name("아무거나")                         # 텍스트 입력
        si_page.clear_field_with_keyboard(si_page.NAME_INPUT)  # 키보드로 전체 삭제
        si_page.enter_email(VALID_EMAIL)                       # 다른 필드 클릭 → blur 발생

        error_messages = si_page.wait_for_error_containing("이름")
        assert any("이름" in msg for msg in error_messages), \
            f"[BUG] 이름 미입력 오류 메시지가 출력되지 않았습니다. 실제 메시지: {error_messages}"
        logger.info(f"[SI-012] 출력된 오류 메시지 목록: {error_messages}")

    # ---------------------------------------------------------------------------------
    def test_SI_013_email_uppercase_auto_convert(self, driver, si_page):
        """
        [SI-013] 이메일 대문자 입력
        이메일 입력칸에 대문자를 입력하면 자동으로 소문자로 변환되어야 한다.
        """
        si_page.enter_email("TESTUSER@EXAMPLE.COM")

        actual_value = si_page.get_email_input_value()
        assert actual_value == actual_value.lower(), \
            f"[BUG] 이메일이 소문자로 변환되지 않았습니다. 실제 값: {actual_value}"
        logger.info(f"[SI-013] 변환된 이메일 값: {actual_value}")

    # ---------------------------------------------------------------------------------
    def test_SI_014_login_link_navigation(self, driver, si_page):
        """
        [SI-014] 로그인 버튼 이동 확인
        회원가입 페이지의 로그인 링크 클릭 시 로그인 페이지로 이동해야 한다.
        """
        si_page.click_login_link()

        assert si_page.is_on_login_page(), \
            f"[BUG] 로그인 링크 클릭 후 로그인 페이지로 이동하지 않았습니다. 현재 URL: {driver.current_url}"
        logger.info(f"[SI-014] 이동된 URL: {driver.current_url}")

    # ---------------------------------------------------------------------------------
    def test_SI_015_input_max_length(self, driver):
        """
        [SI-015] 입력 필드 길이 테스트
        각 입력 필드에 500자 이상 입력 시 '길이가 너무 깁니다' 안내 메시지가 출력되어야 한다.
        """
        si_page = SIPage(driver)
        failures = []

        long_email    = "a" * 490 + "@test.com"
        long_password = "A1!" + "a" * 497
        long_name     = "테" * 500

        # 케이스 1: 이메일
        accidentally_signed_up = False
        try:
            si_page.open()
            si_page.click_SI_button()
            si_page.enter_email(long_email)
            si_page.enter_password(VALID_PASSWORD)
            si_page.enter_name(VALID_NAME)
            si_page.check_all_terms()
            si_page.click_create_account()

            if si_page.is_signup_successful():
                accidentally_signed_up = True
                failures.append("[BUG] 이메일 500자 초과 시 가입이 성공했습니다.")
            else:
                actual_msg = si_page.get_alert_message()
                assert "길이" in actual_msg
                logger.info(f"[SI-015] 이메일 길이 초과 메시지: {actual_msg}")

        except (AssertionError, TimeoutException):
            failures.append("[BUG] 이메일 500자 초과 시 길이 안내 메시지가 출력되지 않았습니다.")
        finally:
            if accidentally_signed_up:
                try:
                    AdPage(driver).delete_account(long_email)
                    logger.warning("[SI-015] 이메일 케이스 - 의도치 않은 가입 → 회원탈퇴 완료")
                except Exception as e:
                    logger.error(f"[SI-015] 이메일 케이스 - 회원탈퇴 실패: {e}")

        # 케이스 2: 비밀번호
        accidentally_signed_up = False
        try:
            si_page.open()
            si_page.click_SI_button()
            si_page.enter_email(VALID_EMAIL)
            si_page.enter_password(long_password)
            si_page.enter_name(VALID_NAME)
            si_page.check_all_terms()
            si_page.click_create_account()

            if si_page.is_signup_successful():
                accidentally_signed_up = True
                failures.append("[BUG] 비밀번호 500자 초과 시 가입이 성공했습니다.")
            else:
                actual_msg = si_page.get_alert_message()
                assert "길이" in actual_msg
                logger.info(f"[SI-015] 비밀번호 길이 초과 메시지: {actual_msg}")

        except (AssertionError, TimeoutException):
            failures.append("[BUG] 비밀번호 500자 초과 시 길이 안내 메시지가 출력되지 않았습니다.")
        finally:
            if accidentally_signed_up:
                try:
                    AdPage(driver).delete_account(VALID_EMAIL)
                    logger.warning("[SI-015] 비밀번호 케이스 - 의도치 않은 가입 → 회원탈퇴 완료")
                except Exception as e:
                    logger.error(f"[SI-015] 비밀번호 케이스 - 회원탈퇴 실패: {e}")

        # 케이스 3: 이름
        accidentally_signed_up = False
        try:
            si_page.open()
            si_page.click_SI_button()
            si_page.enter_email(VALID_EMAIL)
            si_page.enter_password(VALID_PASSWORD)
            si_page.enter_name(long_name)
            si_page.check_all_terms()
            si_page.click_create_account()

            if si_page.is_signup_successful():
                accidentally_signed_up = True
                failures.append("[BUG] 이름 500자 초과 시 가입이 성공했습니다.")
            else:
                actual_msg = si_page.get_alert_message()
                assert "길이" in actual_msg
                logger.info(f"[SI-015] 이름 길이 초과 메시지: {actual_msg}")

        except (AssertionError, TimeoutException):
            failures.append("[BUG] 이름 500자 초과 시 길이 안내 메시지가 출력되지 않았습니다.")
        finally:
            if accidentally_signed_up:
                try:
                    AdPage(driver).delete_account(VALID_EMAIL)
                    logger.warning("[SI-015] 이름 케이스 - 의도치 않은 가입 → 회원탈퇴 완료")
                except Exception as e:
                    logger.error(f"[SI-015] 이름 케이스 - 회원탈퇴 실패: {e}")

        assert not failures, "\n".join(failures)
