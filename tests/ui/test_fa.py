"""
회원가입 기능 테스트 스크립트.
"""

import pytest
import logging
from pages.fa_page import FAPage

logger = logging.getLogger(__name__)

# --- 테스트 공통 데이터 ------------------------------------------------------------
VALID_EMAIL    = "qa_testuser@mailtest.com"   # 실제 가입되지 않은 테스트용 이메일
VALID_PASSWORD = "Test123!@#"                 # 유효한 비밀번호 (8자 이상, 영문+숫자+특수문자)
VALID_NAME     = "테스트유저"


class TestSignup:
    """회원가입 검증 테스트"""

    # ---------------------------------------------------------------------------------
    def test_SI_001_invalid_email_format(self, driver):
        """
        [SI-001] 이메일 유효성 완전
        이메일 입력 칸에 '@', '.' 없이 입력 후 가입 시도 시
        '이메일 주소가 올바르지 않습니다.' 오류 메시지가 출력되어야 한다.
        """
        
        fa_page = FAPage(driver)
        fa_page.open()
        fa_page.click_FA_button()

        
        fa_page.enter_email("invalidemail")
        fa_page.enter_password(VALID_PASSWORD)
        fa_page.enter_name(VALID_NAME)
        fa_page.check_all_terms()
        fa_page.click_create_account()

        error_msg = fa_page.get_error_message()
        assert "올바르지 않" in error_msg or "invalid" in error_msg.lower(), \
            f"예상 오류 메시지가 출력되지 않았습니다. 실제 메시지: {error_msg}"
        logger.info(f"[SI-001] 출력된 오류 메시지: {error_msg}")

    # ---------------------------------------------------------------------------------
    def test_SI_002_duplicate_email(self, driver, test_user):
        """
        [SI-002] 이메일 중복 검사
        이미 가입된 계정과 동일한 이메일 입력 시
        '이미 가입된 이메일 주소입니다.' 오류 메시지가 출력되어야 한다.
        """
        fa_page = FAPage(driver)
        fa_page.open()
        fa_page.click_FA_button()

        fa_page.enter_email("qa5team2-01@elicer.com")
        fa_page.enter_name("")
        

        error_messages = fa_page.wait_for_error_containing("이미 가입")
        assert any("이미 가입" in msg or "already" in msg.lower() for msg in error_messages), \
            f"중복 이메일 오류 메시지가 출력되지 않았습니다. 실제 메시지: {error_messages}"
        logger.info(f"[SI-002] 출력된 오류 메시지 목록: {error_messages}")

    # ---------------------------------------------------------------------------------
    def test_SI_003_email_whitespace(self, driver):
        """
        [SI-003] 이메일 공백 체크
        케이스 1: '@' 앞뒤 공백 입력 → 공백 관련 오류 메시지 출력
        케이스 2: 이메일 앞뒤 공백 입력 → 자동으로 공백 제거 후 정상 처리
        """
        fa_page = FAPage(driver)
        fa_page.open()
        fa_page.click_FA_button()

        fa_page.enter_email("test @example.com")
        fa_page.enter_password(VALID_PASSWORD)
        fa_page.enter_name(VALID_NAME)
        fa_page.check_all_terms()
        fa_page.click_create_account()
        error_msg = fa_page.get_error_message()
        assert ("공백" in error_msg or "space" in error_msg.lower()
                or "올바르지 않" in error_msg), \
            f"'@' 앞 공백 오류 메시지가 출력되지 않았습니다. 실제 메시지: {error_msg}"
        logger.info(f"[SI-003] 케이스 1 오류 메시지: {error_msg}")

        fa_page.open()
        fa_page.click_FA_button()
        fa_page.enter_email("  qa_testuser@mailtest.com  ")
        actual_value = fa_page.get_email_input_value()
        assert actual_value == actual_value.strip(), \
            f"이메일 앞뒤 공백이 자동으로 제거되지 않았습니다. 실제 값: '{actual_value}'"
        logger.info(f"[SI-003] 케이스 2 공백 제거 후 값: '{actual_value}'")

    # ---------------------------------------------------------------------------------
    def test_SI_004_required_field_missing(self, driver):
        """
        [SI-004] 회원가입 필수 입력 필드 누락 검증
        이메일, 비밀번호, 이름을 비웠을 시 각 필드에 '이 입력란을 작성하세요'
        토스트 메세지 알림이 떠야한다.
        """
        fa_page = FAPage(driver)

        fa_page.open()
        fa_page.click_FA_button()
        fa_page.enter_password(VALID_PASSWORD)
        fa_page.enter_name(VALID_NAME)
        fa_page.check_all_terms()
        fa_page.click_create_account()
        msg = fa_page.get_field_validation_message(fa_page.EMAIL_INPUT)
        assert "작성하세요" in msg or len(msg) > 0, \
            f"이메일 미입력 유효성 메시지가 없습니다. 실제: {msg}"
        logger.info(f"[SI-004] 이메일 미입력 메시지: {msg}")

        fa_page.open()
        fa_page.click_FA_button()
        fa_page.enter_email(VALID_EMAIL)
        fa_page.enter_name(VALID_NAME)
        fa_page.check_all_terms()
        fa_page.click_create_account()
        msg = fa_page.get_field_validation_message(fa_page.PASSWORD_INPUT)
        assert "작성하세요" in msg or len(msg) > 0, \
            f"비밀번호 미입력 유효성 메시지가 없습니다. 실제: {msg}"
        logger.info(f"[SI-004] 비밀번호 미입력 메시지: {msg}")

        fa_page.open()
        fa_page.click_FA_button()
        fa_page.enter_email(VALID_EMAIL)
        fa_page.enter_password(VALID_PASSWORD)
        fa_page.check_all_terms()
        fa_page.click_create_account()
        msg = fa_page.get_field_validation_message(fa_page.NAME_INPUT)
        assert "작성하세요" in msg or len(msg) > 0, \
            f"이름 미입력 유효성 메시지가 없습니다. 실제: {msg}"
        logger.info(f"[SI-004] 이름 미입력 메시지: {msg}")

    # ---------------------------------------------------------------------------------
    def test_SI_005_invalid_password(self, driver):
        """
        [SI-005] 비밀번호 유효성 확인
        8자 미만 또는 영문/숫자/특수문자 조합이 아닌 비밀번호 입력 시
        가입 버튼이 비활성화되거나 오류 메시지가 출력되어야 한다.
        """
        fa_page = FAPage(driver)
        fa_page.open()
        fa_page.click_FA_button()

        fa_page.enter_email(VALID_EMAIL)
        fa_page.enter_password("Ab1!")
        fa_page.enter_name(VALID_NAME)
        fa_page.check_all_terms()

        is_enabled = fa_page.is_create_account_button_enabled()
        if is_enabled:
            fa_page.click_create_account()
            error_msg = fa_page.get_error_message()
            assert error_msg and len(error_msg.strip()) > 0, \
                "유효하지 않은 비밀번호 입력 시 오류 메시지가 출력되지 않았습니다."
            logger.info(f"[SI-005] 오류 메시지: {error_msg}")
        else:
            logger.info("[SI-005] 가입 버튼이 비활성화 상태입니다. (정상)")

    # ---------------------------------------------------------------------------------
    def test_SI_006_terms_not_agreed(self, driver):
        """
        [SI-006] 약관동의 확인
        필수 약관에 동의하지 않은 채 [회원가입] 버튼이 비활성화 상태여야 한다.
        """
        fa_page = FAPage(driver)
        fa_page.open()
        fa_page.click_FA_button()

        fa_page.enter_email(VALID_EMAIL)
        fa_page.enter_password(VALID_PASSWORD)
        fa_page.enter_name(VALID_NAME)

        # 약관 미동의 상태에서 버튼 비활성화 여부
        is_enabled = fa_page.is_create_account_button_enabled()
        assert not is_enabled, "약관 미동의 상태에서 [회원 가입] 버튼이 활성화되어 있습니다."
        logger.info("[SI-006] 약관 미동의 시 가입 버튼 비활성화 확인 (정상)")

    # ---------------------------------------------------------------------------------
    def test_SI_007_minor_guardian_button(self, driver):
        """
        [SI-007] 연령 미달 시 보호자 인증 전환 확인
        [14세 이상] 항목만 체크 해제 시
        하단 버튼이 [회원가입] → [보호자 인증하기]으로 변경되어야 한다.
        """
        fa_page = FAPage(driver)
        fa_page.open()
        fa_page.click_FA_button()

        fa_page.enter_email(VALID_EMAIL)
        fa_page.enter_password(VALID_PASSWORD)
        fa_page.enter_name(VALID_NAME)
        fa_page.check_all_terms()

        fa_page.uncheck_age_checkbox()

        button_text = fa_page.get_submit_button_text()
        assert button_text == "보호자 인증하기", \
            f"14세 미만 선택 시 버튼 텍스트가 변경되지 않았습니다. 실제 텍스트: {button_text}"
        logger.info(f"[SI-007] 버튼 텍스트 변경 확인: {button_text}")

    # ---------------------------------------------------------------------------------
    def test_SI_008_password_tooltip(self, driver):
        """
        [SI-008] 비밀번호 특수문자 가이드(툴팁) 노출 확인
        비밀번호 입력란 아래 ⓘ 아이콘에 마우스 커서를 올렸을 때
        사용 가능한 특수문자 목록이 포함된 툴팁 박스가 노출되어야 한다.
        """
        fa_page = FAPage(driver)
        fa_page.open()
        fa_page.click_FA_button()

        fa_page.hover_password_info_icon()

        tooltip_text = fa_page.get_tooltip_text()
        assert tooltip_text and len(tooltip_text.strip()) > 0, \
            "툴팁 박스가 노출되지 않았거나 내용이 비어있습니다."
        logger.info(f"[SI-008] 툴팁 내용: {tooltip_text}")

    # ---------------------------------------------------------------------------------
    def test_SI_009_name_empty(self, driver):
        """
        [SI-009] 이름 빈칸
        이름 입력칸에서 아무 문자열이나 썼다가 지웠을시
        '이름을 입력해주세요.' 알림창이 노출되어야 한다.
        """
        fa_page = FAPage(driver)
        fa_page.open()
        fa_page.click_FA_button()

        # 이름 필드 클릭 후 다른 필드로 이동하여 blur 유도
        
        fa_page.enter_name("아무거나")                        # 텍스트 입력
        fa_page.clear_field_with_keyboard(fa_page.NAME_INPUT) # 키보드로 전체 삭제
        fa_page.enter_email(VALID_EMAIL)                      # 다른 필드 클릭 → blur 발생

        error_messages = fa_page.wait_for_error_containing("이름")
        assert any("이름" in msg or "name" in msg.lower() for msg in error_messages), \
            f"이름 미입력 오류 메시지가 출력되지 않았습니다. 실제 메시지: {error_messages}"
        logger.info(f"[SI-009] 출력된 오류 메시지 목록: {error_messages}")

    # ---------------------------------------------------------------------------------
    def test_SI_010_email_uppercase_auto_convert(self, driver):
        """
        [SI-010] 이메일 대문자 입력
        이메일 입력칸에 대문자를 입력하면 자동으로 소문자로 변환되어야 한다.
        """
        fa_page = FAPage(driver)
        fa_page.open()
        fa_page.click_FA_button()

        fa_page.enter_email("TESTUSER@EXAMPLE.COM")

        actual_value = fa_page.get_email_input_value()
        assert actual_value == actual_value.lower(), \
            f"이메일이 소문자로 변환되지 않았습니다. 실제 값: {actual_value}"
        logger.info(f"[SI-010] 변환된 이메일 값: {actual_value}")

    # ---------------------------------------------------------------------------------
    def test_SI_011_login_link_navigation(self, driver):
        """
        [SI-011] 로그인 버튼 이동 확인
        회원가입 페이지의 로그인 링크 클릭 시 로그인 페이지로 이동해야 한다.
        """
        fa_page = FAPage(driver)
        fa_page.open()
        fa_page.click_FA_button()

        fa_page.click_login_link()

        assert fa_page.is_on_login_page(), \
            f"로그인 링크 클릭 후 로그인 페이지로 이동하지 않았습니다. 현재 URL: {driver.current_url}"
        logger.info(f"[SI-011] 이동된 URL: {driver.current_url}")

    # ---------------------------------------------------------------------------------
    def test_SI_012_input_max_length(self, driver):
        """
        [SI-012] 이메일, 비밀번호, 이름이 길어도 상관 없는지
        각 입력 필드에 500자 이상 입력 시 '길이가 너무 깁니다' 안내 메시지가 출력되어야 한다.
        """
        fa_page = FAPage(driver)

        # 500자 이상 테스트 데이터 (유효한 형식 유지)
        long_email    = "a" * 490 + "@test.com"   # 499자, 유효한 이메일 형식
        long_password = "A1!" + "a" * 497          # 500자, 비밀번호 형식 충족
        long_name     = "테" * 500                  # 500자

        fa_page.open()
        fa_page.click_FA_button()
        fa_page.enter_email(long_email)
        fa_page.enter_password(VALID_PASSWORD)
        fa_page.enter_name(VALID_NAME)
        fa_page.check_all_terms()
        fa_page.click_create_account()
        actual_msg = fa_page.get_alert_message()
        assert "길이" in actual_msg, \
            f"[BUG] 500자 초과 이메일 입력 시 길이 안내 메시지가 아닌 서버 오류 발생. 실제 메시지: {actual_msg}"
        logger.info(f"[SI-012] 이메일 길이 초과 메시지: {actual_msg}")

        fa_page.open()
        fa_page.click_FA_button()
        fa_page.enter_email(VALID_EMAIL)
        fa_page.enter_password(long_password)
        fa_page.enter_name(VALID_NAME)
        fa_page.check_all_terms()
        fa_page.click_create_account()
        actual_msg = fa_page.get_alert_message()
        assert "길이" in actual_msg, \
            f"[BUG] 500자 초과 비밀번호 입력 시 길이 안내 메시지가 아닌 서버 오류 발생. 실제 메시지: {actual_msg}"
        logger.info(f"[SI-012] 비밀번호 길이 초과 메시지: {actual_msg}")

        fa_page.open()
        fa_page.click_FA_button()
        fa_page.enter_email(VALID_EMAIL)
        fa_page.enter_password(VALID_PASSWORD)
        fa_page.enter_name(long_name)
        fa_page.check_all_terms()
        fa_page.click_create_account()
        actual_msg = fa_page.get_alert_message()
        assert "길이" in actual_msg, \
            f"[BUG] 500자 초과 이름 입력 시 길이 안내 메시지가 아닌 서버 오류 발생. 실제 메시지: {actual_msg}"
        logger.info(f"[SI-012] 이름 길이 초과 메시지: {actual_msg}")

