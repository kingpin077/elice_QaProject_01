"""
로그인 기능 테스트 스크립트.
"""
import allure
import logging
import pytest
from pages.li_page import LIPage
from selenium.webdriver.support import expected_conditions as EC


logger = logging.getLogger(__name__)

# parametrize에서 직접 사용하는 고정값 (fixture 사용 불가)
_UNREGISTERED_ID = "notregistered@test.com"
_VALID_ID        = "qa5team2-01@elicer.com"
_VALID_PASSWORD  = "test0426!"


# --- Fixture ---
@pytest.fixture
def li_page(driver):
    """로그인 페이지 픽스처 - 페이지 이동 포함"""
    page = LIPage(driver)
    page.open()
    return page

@allure.feature("로그인 기능")
class TestLogin:
    """로그인 기능 검증 테스트"""

    # ---------------------------------------------------------------------------------
    @pytest.mark.smoke
    @allure.title("[LI-001] 정상 로그인 테스트")
    @allure.description("""가입된 계정의 이메일과 비밀번호 입력 후 로그인 시도 시
        로그인 성공 후 메인 페이지로 이동해야 한다.
        """)
    @allure.story("정상 로그인")
    def test_LI_001_login_success(self, driver, li_page, base_url, test_data):

        li_page.login(test_data["valid_id"], test_data["valid_password"])

        assert li_page.is_login_successful(), \
            f"[BUG] 정상 로그인 후 메인 페이지 이동에 실패했습니다. 현재 URL: {driver.current_url}"
        logger.info(f"[LI-001] 로그인 성공 후 URL: {driver.current_url}")

    # ---------------------------------------------------------------------------------
    @pytest.mark.smoke
    @allure.title("[LI-002~004] 빈칸 로그인 테스트")
    @allure.description("""ID 또는 PW 미입력 시 해당 필드에 토스트 메시지가 출력되어야 한다.""")
    @allure.story("로그인 실패")
    @pytest.mark.parametrize("setup_id, setup_pw, locator_attr, description", [
        (None,       _VALID_PASSWORD, "LOGIN_ID_INPUT", "ID 미입력"),
        (_VALID_ID,  None,            "PASSWORD_INPUT",  "비밀번호 미입력"),
        (None,       None,            "LOGIN_ID_INPUT",  "ID/PW 모두 미입력"),
    ])
    def test_LI_002_004_empty_field(self, driver, li_page, setup_id, setup_pw, locator_attr, description):
        if setup_id:
            li_page.enter_id(setup_id)
        if setup_pw:
            li_page.enter_password(setup_pw)
        li_page.click_login()

        locator = getattr(li_page, locator_attr)
        msg = li_page.get_field_validation_message(locator)
        assert len(msg) > 0, \
            f"[BUG] [{description}] 토스트 메시지가 출력되지 않았습니다. 실제: {msg}"
        logger.info(f"[LI-002~004] {description} 토스트 메시지: {msg}")

    # ---------------------------------------------------------------------------------
    @pytest.mark.smoke
    @allure.title("[LI-005] 로그인 이메일 유효성 검사 테스트")
    @allure.description("""이메일 형식이 완성되지 않는 동안 실시간으로 오류 메시지가 출력되어야 한다.""")
    @allure.story("로그인 실패")
    def test_LI_005_invalid_email_format(self, driver, li_page, test_data):

        email_field = li_page.wait.until(EC.visibility_of_element_located(li_page.LOGIN_ID_INPUT))

        # 1단계: @ 앞 파트만 입력
        email_field.send_keys("test.123")
        li_page.click(li_page.PASSWORD_INPUT)
        error_messages = li_page.wait_for_error_containing("잘못된 이메일")
        assert any("잘못된 이메일" in msg for msg in error_messages), \
            f"[BUG] 로컬 파트만 입력 시 오류 메시지가 출력되지 않았습니다. 실제: {error_messages}"
        logger.info(f"[LI-005] 1단계 오류 메시지: {error_messages}")

        # 2단계: @ 추가
        email_field.send_keys("@")
        error_messages = li_page.get_all_error_messages()
        assert any("잘못된 이메일" in msg for msg in error_messages), \
            f"[BUG] '@' 입력 후에도 오류 메시지가 유지되어야 합니다. 실제: {error_messages}"
        logger.info(f"[LI-005] 2단계 오류 메시지: {error_messages}")

        # 3단계: . 없는 도메인 추가
        email_field.send_keys("example")
        error_messages = li_page.get_all_error_messages()
        assert any("잘못된 이메일" in msg for msg in error_messages), \
            f"[BUG] 도메인 입력 후에도 오류 메시지가 유지되어야 합니다. 실제: {error_messages}"
        logger.info(f"[LI-005] 3단계 오류 메시지: {error_messages}")

        # 4단계-1: 완성된 이메일(xxx@xxx.xxx) → 오류 사라져야 함
        email_field.send_keys(".com")
        li_page.wait_for_no_error()
        assert len(driver.find_elements(*li_page.ERROR_MESSAGE)) == 0, \
            "[BUG] 완성된 이메일(xxx@xxx.xxx) 입력 후 오류 메시지가 사라지지 않았습니다."
        logger.info("[LI-005] 4단계-1: xxx@xxx.xxx 형식 오류 메시지 정상 제거")

        # 4단계-2: 완성된 이메일(xxx@xxx.xx.xx) → 오류 사라져야 함
        li_page.open()
        email_field = li_page.wait.until(EC.visibility_of_element_located(li_page.LOGIN_ID_INPUT))
        email_field.send_keys("test.user@mail.co.kr")
        li_page.wait_for_no_error()
        assert len(driver.find_elements(*li_page.ERROR_MESSAGE)) == 0, \
            "[BUG] 완성된 이메일(xxx@xxx.xx.xx) 입력 후 오류 메시지가 사라지지 않았습니다."
        logger.info("[LI-005] 4단계-2: xxx@xxx.xx.xx 형식 오류 메시지 정상 제거")

        # 토스트 메시지 케이스
        for email, expected_text, description in [
            ("invalidemail",  "@",  "'@' 미포함 입력"),
            ("@example.com",  "앞", "'@' 앞부분 없는 입력"),
            ("test@",         "뒷", "'@' 뒷부분 없는 입력"),
        ]:
            li_page.open()
            li_page.enter_id(email)
            li_page.enter_password(test_data["valid_password"])
            li_page.click_login()
            msg = li_page.get_field_validation_message(li_page.LOGIN_ID_INPUT)
            assert expected_text in msg, \
                f"[BUG] [{description}] 토스트 메시지가 올바르지 않습니다. 실제: {msg}"
            logger.info(f"[LI-005] {description} 토스트 메시지: {msg}")

    # ---------------------------------------------------------------------------------
    @allure.title("[LI-006] 8자 미만 비밀번호 입력")
    @allure.description("""비밀번호 8자 미만 입력 시 오류 메시지가 출력되어야 한다.""")
    @allure.story("로그인 실패")
    def test_LI_006_short_password(self, driver, li_page, test_data):

        li_page.enter_id(test_data["valid_id"])
        li_page.enter_password("Ab1!")
        li_page.click_login()

        error_messages = li_page.wait_for_error_containing("8자리")
        assert any("8자리" in msg for msg in error_messages), \
            f"[BUG] 비밀번호 길이 오류 메시지가 출력되지 않았습니다. 실제: {error_messages}"
        logger.info(f"[LI-006] 오류 메시지: {error_messages}")

    # ---------------------------------------------------------------------------------
    @pytest.mark.smoke
    @allure.title("[LI-007~009] 잘못된 자격증명 로그인 테스트")
    @allure.description("""미가입 이메일, 틀린 비밀번호, 대소문자 반전 비밀번호 입력 시
                        '이메일 또는 비밀번호가 일치하지 않습니다.' 오류 메시지가 출력되어야 한다.
    """)
    @pytest.mark.parametrize("login_id, password, description", [
        (_UNREGISTERED_ID, _VALID_PASSWORD, "미가입 이메일"),
        (_VALID_ID,        "WrongPassword!1", "틀린 비밀번호"),
        (_VALID_ID,        None,              "대소문자 반전 비밀번호"),
    ])
    @allure.story("로그인 실패")
    def test_LI_007_008_009_wrong_credentials(self, driver, li_page, login_id, password, description):

        # 대소문자 반전은 None으로 전달받아 swapcase 처리
        actual_password = _VALID_PASSWORD.swapcase() if password is None else password

        li_page.enter_id(login_id)
        li_page.enter_password(actual_password)
        li_page.click_login()

        error_messages = li_page.wait_for_error_containing("일치하지 않")
        assert any("일치하지 않" in msg for msg in error_messages), \
            f"[BUG] [{description}] 오류 메시지가 출력되지 않았습니다. 실제: {error_messages}"
        logger.info(f"[LI-007/008/009] {description} 오류 메시지: {error_messages}")

    # ---------------------------------------------------------------------------------
    @allure.title("[LI-010] 비밀번호 가림 표시 확인")
    @allure.description("""비밀번호 입력 후 눈 아이콘 클릭 시 입력값이 노출되어야 한다.""")
    @allure.story("로그인 실패")
    def test_LI_010_password_visibility_toggle(self, driver, li_page, test_data):

        li_page.enter_password(test_data["valid_password"])

        assert li_page.get_password_input_type() == "password", \
            "[BUG] 기본 상태에서 비밀번호가 가려지지 않았습니다."
        logger.info("[LI-010] 기본 상태: 비밀번호 가림 확인")

        li_page.toggle_password_visibility()
        assert li_page.get_password_input_type() == "text", \
            "[BUG] 눈 아이콘 클릭 후 비밀번호가 노출되지 않았습니다."
        logger.info("[LI-010] 눈 아이콘 클릭 후: 비밀번호 노출 확인")

    # ---------------------------------------------------------------------------------
    @pytest.mark.smoke
    @allure.title("[LI-011] 로그인 연속 틀림 테스트")
    @allure.description("""일정 횟수 초과 후 로그인 제한 메시지(5분 후에 시도하십시오)가 출력되어야 한다.""")
    @allure.story("로그인 실패")
    def test_LI_011_login_attempt_limit(self, driver, li_page, test_data):

        for attempt in range(10):
            li_page.clear_field_with_keyboard(li_page.LOGIN_ID_INPUT)
            li_page.enter_id(test_data["lock_test_id"])
            li_page.clear_field_with_keyboard(li_page.PASSWORD_INPUT)
            li_page.enter_password(f"WrongPassword{attempt}!1")
            li_page.click_login()

            error_messages = li_page.wait_for_error_containing_any(["일치하지 않", "5분 후"])
            logger.info(f"[LI-011] {attempt + 1}회 시도, 메시지: {error_messages}")

            if any("5분 후" in msg for msg in error_messages):
                break

        assert any("5분 후" in msg for msg in error_messages), \
            f"[BUG] 로그인 시도 제한 메시지가 출력되지 않았습니다. 실제: {error_messages}"
        logger.info(f"[LI-011] 제한 메시지: {error_messages}")

        # 잠금 상태에서 올바른 비밀번호로 재시도 → 차단 확인
        li_page.clear_field_with_keyboard(li_page.LOGIN_ID_INPUT)
        li_page.enter_id(test_data["lock_test_id"])
        li_page.clear_field_with_keyboard(li_page.PASSWORD_INPUT)
        li_page.enter_password(test_data["lock_test_password"])
        li_page.click_login()

        error_messages = li_page.wait_for_error_containing_any(["5분 후", "일치하지 않"])
        assert any("5분 후" in msg for msg in error_messages), \
            f"[BUG] 잠금 후 올바른 비밀번호로도 로그인이 차단되어야 합니다. 실제: {error_messages}"
        logger.info(f"[LI-011] 잠금 상태에서 정상 비밀번호 시도 결과: {error_messages}")
