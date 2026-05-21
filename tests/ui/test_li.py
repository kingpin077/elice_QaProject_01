"""
로그인 기능 테스트 스크립트.
"""

import logging
from pages.li_page import LIPage
from selenium.webdriver.support import expected_conditions as EC


logger = logging.getLogger(__name__)

# --- 테스트 공통 데이터 ------------------------------------------------------------
VALID_ID          = "qa5team2-01@elicer.com"  # 가입된 계정 이메일
VALID_PASSWORD    = "test0426!"               # 가입된 계정 비밀번호
UNREGISTERED_ID   = "notregistered@test.com"  # 미가입 계정 이메일

LOCK_TEST_ID       = "qa5team2-locktest@elicer.com"  # LI-010 전용 아이디
LOCK_TEST_PASSWORD    = "test0426!"               # LI-010 전용 비밀번호


class TestLogin:
    """로그인 기능 검증 테스트"""

    # ---------------------------------------------------------------------------------
    def test_LI_001_empty_id(self, driver):
        """
        [LI-001] ID를 공란으로 두고 로그인 시도
        ID를 미입력한 상태로 로그인 버튼 클릭 시
        ID를 입력하라는 토스트 메시지가 출력되어야 한다.
        """
        li_page = LIPage(driver)
        li_page.open()

        li_page.enter_password(VALID_PASSWORD)
        li_page.click_login()

        msg = li_page.get_field_validation_message(li_page.LOGIN_ID_INPUT)
        assert len(msg) > 0, \
            f"[BUG] ID 미입력 토스트 메시지가 출력되지 않았습니다. 실제: {msg}"
        logger.info(f"[LI-001] ID 미입력 토스트 메시지: {msg}")

    # ---------------------------------------------------------------------------------
    def test_LI_002_empty_password(self, driver):
        """
        [LI-002] PW를 공란으로 로그인 시도
        PW를 미입력한 상태로 로그인 버튼 클릭 시
        비밀번호를 입력하라는 토스트 메시지가 출력되어야 한다.
        """
        li_page = LIPage(driver)
        li_page.open()

        li_page.enter_id(VALID_ID)
        li_page.click_login()

        msg = li_page.get_field_validation_message(li_page.PASSWORD_INPUT)
        assert len(msg) > 0, \
            f"[BUG] 비밀번호 미입력 토스트 메시지가 출력되지 않았습니다. 실제: {msg}"
        logger.info(f"[LI-002] 비밀번호 미입력 토스트 메시지: {msg}")

    # ---------------------------------------------------------------------------------
    def test_LI_003_empty_id_and_password(self, driver):
        """
        [LI-003] ID/PW 통합 빈칸 테스트
        아무것도 입력하지 않고 로그인 버튼 클릭 시
        '이 입력란을 작성하세요' 토스트 메시지가 출력되어야 한다.
        """
        li_page = LIPage(driver)
        li_page.open()

        li_page.click_login()

        msg = li_page.get_field_validation_message(li_page.LOGIN_ID_INPUT)
        assert "작성하세요" in msg or len(msg) > 0, \
            f"[BUG] 빈칸 로그인 시도 토스트 메시지가 출력되지 않았습니다. 실제: {msg}"
        logger.info(f"[LI-003] 빈칸 토스트 메시지: {msg}")

    # ---------------------------------------------------------------------------------
    def test_LI_004_invalid_email_format(self, driver):
        """
        [LI-004] 로그인 이메일 유효성 검사
        이메일 형식이 완성되지 않는 동안 실시간으로 오류 메시지가 출력되어야 한다.
        """
        li_page = LIPage(driver)

        # -- 케이스 1: 실시간 검증 (단계별 타이핑) --------------------------
        li_page.open()
        email_field = li_page.wait.until(EC.visibility_of_element_located(li_page.LOGIN_ID_INPUT))

        # 1단계: @ 앞 파트만 입력 (미완성)
        email_field.send_keys("test.123")
        li_page.click(li_page.PASSWORD_INPUT)  # blur 유도
        error_messages = li_page.wait_for_error_containing("잘못된 이메일")
        assert any("잘못된 이메일" in msg for msg in error_messages), \
            f"[BUG] 로컬 파트만 입력 시 오류 메시지가 출력되지 않았습니다. 실제: {error_messages}"
        logger.info(f"케이스1 [LI-004] 1단계 오류 메시지: {error_messages}")

        # 2단계: @ 추가 (미완성)
        email_field.send_keys("@")
        error_messages = li_page.get_all_error_messages()
        assert any("잘못된 이메일" in msg for msg in error_messages), \
            f"[BUG] '@' 입력 후에도 오류 메시지가 유지되어야 합니다. 실제: {error_messages}"
        logger.info(f"케이스1 [LI-004] 2단계 오류 메시지: {error_messages}")

        # 3단계: . 없는 도메인 추가 (미완성)
        email_field.send_keys("example")
        error_messages = li_page.get_all_error_messages()
        assert any("잘못된 이메일" in msg for msg in error_messages), \
            f"[BUG] 도메인 입력 후에도 오류 메시지가 유지되어야 합니다. 실제: {error_messages}"
        logger.info(f"케이스1 [LI-004] 3단계 오류 메시지: {error_messages}")

        # 4단계: 완성된 이메일 → 오류 메시지 사라져야 함
        email_field.send_keys(".com")
        import time
        time.sleep(0.5)
        error_elements = driver.find_elements(*li_page.ERROR_MESSAGE)
        assert len(error_elements) == 0, \
            "[BUG] 완성된 이메일(xxx@xxx.xxx) 입력 후 오류 메시지가 사라지지 않았습니다."
        logger.info("케이스1 [LI-004] 4단계-1 케이스 1: xxx@xxx.xxx 형식 오류 메시지 정상 제거")

        # 4단계 케이스 2: xxx@xxx.xx.xx 형식
        li_page.open()
        email_field = li_page.wait.until(EC.visibility_of_element_located(li_page.LOGIN_ID_INPUT))
        email_field.send_keys("test.user@mail.co.kr")
        time.sleep(0.5)
        error_elements = driver.find_elements(*li_page.ERROR_MESSAGE)
        assert len(error_elements) == 0, \
            "[BUG] 완성된 이메일(xxx@xxx.xx.xx) 입력 후 오류 메시지가 사라지지 않았습니다."
        logger.info("케이스1 [LI-004] 4단계-2: xxx@xxx.xx.xx 형식 오류 메시지 정상 제거")

        # -- 케이스 2: '@' 없는 입력 → 토스트 메세지 확인 -------------------
        li_page.open()
        li_page.enter_id("invalidemail")
        li_page.enter_password(VALID_PASSWORD)
        li_page.click_login()
        msg = li_page.get_field_validation_message(li_page.LOGIN_ID_INPUT)
        assert "@" in msg, \
            f"[BUG] '@' 미포함 입력 시 토스트 메시지가 출력되지 않았습니다. 실제: {msg}"
        logger.info(f"[LI-004] 케이스 2-1 토스트 메시지: {msg}")

        # -- 케이스 3: '@' 앞부분 없는 입력 → 토스트 메세지 확인 ------------
        li_page.open()
        li_page.enter_id("@example.com")
        li_page.enter_password(VALID_PASSWORD)
        li_page.click_login()
        msg = li_page.get_field_validation_message(li_page.LOGIN_ID_INPUT)
        assert "앞" in msg, \
            f"[BUG] '@' 앞부분 미입력 시 토스트 메시지가 출력되지 않았습니다. 실제: {msg}"
        logger.info(f"[LI-004] 케이스 2-2 토스트 메시지: {msg}")

        # -- 케이스 4: '@' 뒷부분 없는 입력 → 토스트 메세지 확인 ---------
        li_page.open()
        li_page.enter_id("test@")
        li_page.enter_password(VALID_PASSWORD)
        li_page.click_login()
        msg = li_page.get_field_validation_message(li_page.LOGIN_ID_INPUT)
        assert "뒷" in msg, \
            f"[BUG] '@' 뒷부분 미입력 시 토스트 메시지가 출력되지 않았습니다. 실제: {msg}"
        logger.info(f"[LI-004] 케이스 2-3 토스트 메시지: {msg}")

    # ---------------------------------------------------------------------------------
    def test_LI_005_unregistered_email(self, driver):
        """
        [LI-005] 가입하지 않은 이메일 계정 로그인 시도
        미가입 이메일로 로그인 시도 시
        '이메일 또는 비밀번호가 일치하지 않습니다.' 오류 메시지가 출력되어야 한다.
        """
        li_page = LIPage(driver)
        li_page.open()

        li_page.enter_id(UNREGISTERED_ID)
        li_page.enter_password(VALID_PASSWORD)
        li_page.click_login()

        error_messages = li_page.wait_for_error_containing("일치하지 않")
        assert any("일치하지 않" in msg for msg in error_messages), \
            f"[BUG] 미가입 이메일 오류 메시지가 출력되지 않았습니다. 실제: {error_messages}"
        logger.info(f"[LI-005] 오류 메시지: {error_messages}")

    # ---------------------------------------------------------------------------------
    def test_LI_006_short_password(self, driver):
        """
        [LI-006] 8자 미만 비밀번호 입력
        비밀번호 8자 미만 입력 시
        '비밀번호는 8자리 이상 입력해주세요.' 오류 메시지가 출력되어야 한다.
        """
        li_page = LIPage(driver)
        li_page.open()

        li_page.enter_id(VALID_ID)
        li_page.enter_password("Ab1!")  # 4자 (8자 미만)
        li_page.click_login()

        error_messages = li_page.wait_for_error_containing("8자리")
        assert any("8자리" in msg for msg in error_messages), \
            f"[BUG] 비밀번호 길이 오류 메시지가 출력되지 않았습니다. 실제: {error_messages}"
        logger.info(f"[LI-006] 오류 메시지: {error_messages}")

    # ---------------------------------------------------------------------------------
    def test_LI_007_wrong_password(self, driver):
        """
        [LI-007] 가입한 계정과 다른비밀번호 입력
        가입된 계정에 다른 비밀번호 입력 시
        '이메일 또는 비밀번호가 일치하지 않습니다.' 오류 메시지가 출력되어야 한다.
        """
        li_page = LIPage(driver)
        li_page.open()

        li_page.enter_id(VALID_ID)
        li_page.enter_password("WrongPassword!1")
        li_page.click_login()

        error_messages = li_page.wait_for_error_containing("일치하지 않")
        assert any("일치하지 않" in msg for msg in error_messages), \
            f"[BUG] 틀린 비밀번호 오류 메시지가 출력되지 않았습니다. 실제: {error_messages}"
        logger.info(f"[LI-007] 오류 메시지: {error_messages}")

    # ---------------------------------------------------------------------------------
    def test_LI_008_password_visibility_toggle(self, driver):
        """
        [LI-008] 비밀번호 가림 표시 확인
        비밀번호 입력 후 눈 아이콘 클릭 시
        입력값이 노출되고, 다시 클릭 시 가려져야 한다.
        """
        li_page = LIPage(driver)
        li_page.open()

        li_page.enter_password(VALID_PASSWORD)

        # 기본 상태: 비밀번호 가림 확인
        assert li_page.get_password_input_type() == "password", \
            "[BUG] 기본 상태에서 비밀번호가 가려지지 않았습니다."
        logger.info("[LI-008] 기본 상태: 비밀번호 가림 확인")

        # 눈 아이콘 클릭 → 비밀번호 노출
        li_page.toggle_password_visibility()
        assert li_page.get_password_input_type() == "text", \
            "[BUG] 눈 아이콘 클릭 후 비밀번호가 노출되지 않았습니다."
        logger.info("[LI-008] 눈 아이콘 클릭 후: 비밀번호 노출 확인")

    # ---------------------------------------------------------------------------------
    def test_LI_009_password_case_sensitive(self, driver):
        """
        [LI-009] 비밀번호 대소문자 테스트
        가입된 계정의 비밀번호를 대소문자 반대로 입력 시
        '이메일 또는 비밀번호가 일치하지 않습니다.' 오류 메시지가 출력되어야 한다.
        """
        li_page = LIPage(driver)
        li_page.open()

        li_page.enter_id(VALID_ID)
        li_page.enter_password(VALID_PASSWORD.swapcase())  # 대소문자 반전
        li_page.click_login()

        error_messages = li_page.wait_for_error_containing("일치하지 않")
        assert any("일치하지 않" in msg for msg in error_messages), \
            f"[BUG] 대소문자 오류 메시지가 출력되지 않았습니다. 실제: {error_messages}"
        logger.info(f"[LI-009] 오류 메시지: {error_messages}")

    # ---------------------------------------------------------------------------------
    def test_LI_010_login_attempt_limit(self, driver):
        """
        [LI-010] 로그인 연속 틀림 테스트
        틀린 것으로 여러 번 로그인 시도 시
        일정 횟수 초과 후 로그인 제한 메시지(5분 후에 시도하십시오)가 출력되어야 한다.
        """
        li_page = LIPage(driver)
        li_page.open()

        for attempt in range(10):
            li_page.clear_field_with_keyboard(li_page.LOGIN_ID_INPUT)
            li_page.enter_id(LOCK_TEST_ID) 
            li_page.clear_field_with_keyboard(li_page.PASSWORD_INPUT)
            li_page.enter_password(f"WrongPassword{attempt}!1")
            li_page.click_login()

            error_messages = li_page.wait_for_error_containing_any(["일치하지 않", "5분 후"])
            logger.info(f"[LI-010] {attempt + 1}회 시도, 메시지: {error_messages}")

            # 잠금 메시지가 뜨면 루프 종료
            if any("5분 후" in msg for msg in error_messages):
                break

        assert any("5분 후" in msg for msg in error_messages), \
            f"[BUG] 로그인 시도 제한 메시지가 출력되지 않았습니다. 실제: {error_messages}"
        logger.info(f"[LI-010] 제한 메시지: {error_messages}")

        # 잠금 확인 후 → 올바른 계정으로 즉시 재시도
        li_page.clear_field_with_keyboard(li_page.LOGIN_ID_INPUT)
        li_page.enter_id(LOCK_TEST_ID)
        li_page.clear_field_with_keyboard(li_page.PASSWORD_INPUT)
        li_page.enter_password(LOCK_TEST_PASSWORD)  # 올바른 비밀번호
        li_page.click_login()

        # 올바른 계정으로도 로그인이 차단되어야 함
        error_messages = li_page.wait_for_error_containing_any(["5분 후", "일치하지 않"])
        assert any("5분 후" in msg for msg in error_messages), \
            f"[BUG] 잠금 후 올바른 비밀번호로도 로그인이 차단되어야 합니다. 실제: {error_messages}"
        logger.info(f"[LI-010] 잠금 상태에서 정상 비밀번호 시도 결과: {error_messages}")


    # ---------------------------------------------------------------------------------
    def test_LI_011_login_success(self, driver, base_url):
        """
        [LI-011] 정상 로그인 테스트
        가입된 계정의 이메일과 비밀번호 입력 후 로그인 시도 시
        로그인 성공 후 메인 페이지로 이동해야 한다.
        """
        li_page = LIPage(driver)
        li_page.open()

        li_page.login(VALID_ID, VALID_PASSWORD)

        assert li_page.is_login_successful(), \
            f"[BUG] 정상 로그인 후 메인 페이지 이동에 실패했습니다. 현재 URL: {driver.current_url}"
        logger.info(f"[LI-011] 로그인 성공 후 URL: {driver.current_url}")
