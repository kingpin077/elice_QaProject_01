"""
Helpy Chat 메인 화면 UI 테스트 (MN-001~008)

역할 분리:
  - test_main.py  : 시나리오 실행 + assert 검증
  - main_page.py  : 실제 UI 클릭·입력·조회

구성:
  - TestMainSettings    : MN-001~003 (모델·언어 설정)
  - TestMainChatHistory : MN-004~008 (사이드탭 대화 기록)
  - chat_hrefs fixture  : MN-004~008 사전조건(대화 3개) + teardown(정리)
"""

import logging
import time
import allure

import pytest
from selenium import webdriver
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.chrome.options import Options

from conftest import BASE_UI_URL, TEST_USER
from pages.login_page import LoginPage
from pages.main_page import MainPage
from pages.signup_page import SignupPage

logger = logging.getLogger(__name__)


# -------------------------------------------------------------------------
# chat_hrefs fixture 전용 헬퍼 (conftest logged_in_driver와 별도 세션)
# -------------------------------------------------------------------------

def _new_chrome_driver():
    """chat_hrefs setup/teardown 전용 Chrome 드라이버 생성"""
    options = Options()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    return webdriver.Chrome(options=options)


def _login_main_page(driver):
    """
    로그인 후 MainPage 반환
    chat_hrefs에서 대화 생성·삭제할 때 사용 (테스트 본문과 브라우저 세션 분리)
    """
    login_page = LoginPage(driver, BASE_UI_URL)
    signup_page = SignupPage(driver)
    login_page.open()
    login_page.login(TEST_USER["id"], TEST_USER["pw"])
    try:
        signup_page.agree_and_submit()
    except TimeoutException:
        pass
    assert login_page.is_login_successful() is True, "대화 기록 사전 조건 실패: 로그인 불가"
    return MainPage(driver)


@pytest.fixture(scope="class")
def chat_hrefs():
    """
    TestMainChatHistory 전용 class scope fixture

    setup  : 클래스 시작 시 대화 3개 생성 → href 3개 저장 후 브라우저 종료
    yield  : MN-004~008 테스트에서 사전조건으로 href 개수만 확인
    teardown: 클래스 테스트 전부 끝난 뒤 href 목록 기준으로 남은 대화 삭제
             MN-007에서 이미 지운 href는 목록에 없으면 건너뜀
    """
    driver = _new_chrome_driver()
    main_page = _login_main_page(driver)

    hrefs = main_page.create_chat_histories(count=3)
    assert len(hrefs) == 3, f"대화 기록 3개 생성 실패: {len(hrefs)}개"
    logger.info(f"대화 기록 {len(hrefs)}개 생성 완료")

    driver.quit()
    yield hrefs

    driver = _new_chrome_driver()
    try:
        main_page = _login_main_page(driver)
        deleted = main_page.delete_chats_by_hrefs(hrefs)
        logger.info(f"Teardown: 사전 생성 대화 {deleted}개 삭제 완료 ({hrefs})")
    finally:
        driver.quit()

def _is_last_mn002_case(request):
    """MN-002 parametrize 중 이번 실행의 마지막 케이스인지"""
    mn002_items = [
        item for item in request.session.items
        if "test_MN_002[" in item.nodeid
    ]
    return mn002_items and request.node is mn002_items[-1]


@allure.severity(allure.severity_level.TRIVIAL)
@allure.feature("메인 화면")
@allure.story("설정 변경")
class TestMainSettings:
    """
    MN-001~003: 설정 변경 (모델·언어) 테스트

    각 테스트마다 conftest logged_in_driver로 새 브라우저 + 로그인 상태에서 시작
    """

    @pytest.fixture(autouse=True)
    def setup(self, logged_in_driver):
        """logged_in_driver → MainPage 래핑"""
        self.page = MainPage(logged_in_driver)

    @allure.title("[MN-001] 채팅 모델 변경 및 적용 테스트")
    def test_MN_001(self):
        """
        MN-001: 채팅 모델 변경 및 적용

        검증 로직:
          1. switch_to_other_model()로 Helpy Pro Agent ↔ Helpy Edu 전환
          2. get_current_model_name() 반환값이 전환 대상과 같은지 assert
          3. get_model_description() 텍스트가 MODEL_DESCRIPTIONS 허용 목록에 있는지 assert
             (한/영 UI 모두 허용)
        """
        target = self.page.switch_to_other_model()
        new_model_text = self.page.get_current_model_name()
        assert new_model_text == target, f"모델 전환 실패. 현재: {new_model_text}"

        actual_desc = self.page.get_model_description()
        allowed_descs = [t.strip() for t in MainPage.MODEL_DESCRIPTIONS[target] if t.strip()]
        assert actual_desc in allowed_descs, (
            f"설명 텍스트 불일치 ({target}): {actual_desc}"
        )
        logger.info("AI 모델 변경 테스트 성공")

    @pytest.mark.parametrize("lang_name, expected_text", [
        ("English (United States)", {
            "sidebar": ["New Chat", "Search", "Tools", "Agent Explorer"],
            "profile_menu": ["Account Management", "Payment History", "Language Settings", "Customer Center", "Logout"]
        }),
        ("한국어(대한민국)", {
            "sidebar": ["새 대화", "검색", "도구", "에이전트 탐색"],
            "profile_menu": ["계정 관리", "결제 내역", "언어 설정", "고객 센터", "로그아웃"]
        }),
        ("ไทย (ไทย)", {
            "sidebar": ["สร้างการสนทนาใหม่", "ค้นหา", "เครื่องมือ", "สำรวจเอเจนต์"],
            "profile_menu": ["การจัดการบัญชี", "ประวัติการชำระเงิน", "การตั้งค่าภาษา", "ศูนย์บริการลูกค้า", "ออกจากระบบ"]
        }),
        ("日本語 (日本)", {
            "sidebar": ["新しい会話", "検索", "ツール", "エージェントを探索"],
            "profile_menu": ["アカウント管理", "決済履歴", "言語設定", "カスタマーセンター", "ログアウト"]
        })
    ], ids=["영어", "한국어", "태국어", "일본어"])
    @allure.title("[MN-002] 시스템 언어 변경 및 반영 테스트")
    def test_MN_002(self, lang_name, expected_text, request):
        """
        MN-002: 시스템 언어 변경 및 반영 (4개 언어 parametrize)

        흐름:
          
        프로필 → 언어 설정 → lang_name 선택
        dismiss_overlays()로 MUI backdrop·팝업 정리
        사이드바 4개 항목 텍스트를 expected_text["sidebar"]와 인덱스별 assert
        프로필 메뉴 5개 항목 텍스트를 expected_text["profile_menu"]와 인덱스별 assert
        close_profile_menu()로 ESC 정리
        MN-002 마지막 케이스 종료 시에만 한국어 복원
        """
        try:
            self.page.open_profile_menu()
            self.page.open_language_settings()
            self.page.select_language(lang_name)

            self.page.dismiss_overlays()
            self.page.wait_for_sidebar_texts(expected_text["sidebar"])

            sidebar_texts = self.page.get_sidebar_texts()
            for i, expected_sidebar_text in enumerate(expected_text["sidebar"]):
                assert sidebar_texts[i] == expected_sidebar_text, f"{lang_name} 사이드바 [{i}] 텍스트 불일치"

            self.page.open_profile_menu()
            profile_texts = self.page.get_profile_menu_texts()
            for j, expected_profile_text in enumerate(expected_text["profile_menu"]):
                assert profile_texts[j] == expected_profile_text, f"{lang_name} 프로필 메뉴 [{j}] 텍스트 불일치"

            self.page.close_profile_menu()
            logger.info(f"{request.node.callspec.id} 테스트 성공")
        finally:
            if _is_last_mn002_case(request):
                try:
                    restored = self.page.ensure_korean_language()
                    if restored:
                        logger.info("MN-002 종료: UI 언어를 한국어로 복원했습니다.")
                    else:
                        logger.info("MN-002 종료: UI 언어가 이미 한국어입니다.")
                except Exception:
                    logger.warning("MN-002 종료: 한국어 복원 실패", exc_info=True)

    @allure.title("[MN-003] 언어 설정 유지 테스트")
    def test_MN_003(self, test_user):
        """
        MN-003: 언어 변경 유지 (로그아웃·재로그인 후에도 유지)

        검증 로직:
          1. detect_current_language()로 프로필 메뉴 5개 텍스트를 LOCALE_PROFILE_MENUS와
             전체 비교해 현재 언어 판별
          2. change_to_random_other_language()로 다른 언어 랜덤 선택 후 변경
          3. 프로필 메뉴 텍스트가 바뀐 언어 menu 목록과 일치하는지 assert
          4. logout → relogin 후 프로필 메뉴 텍스트가 그대로인지 assert
             (세션·DB에 언어 설정이 저장됐는지 확인)
        """
        try:
            self.page.open_profile_menu()
            time.sleep(0.5)

            current_lang_name, current_label = self.page.detect_current_language()
            assert current_lang_name is not None, "프로필 메뉴로 현재 언어를 판별하지 못했습니다."

            _, _, target_lang_name, target_label = self.page.change_to_random_other_language()
            logger.info(f"언어 변경: {current_label} → {target_label}")

            profile_texts = self.page.get_profile_menu_texts()
            assert profile_texts == MainPage.LOCALE_PROFILE_MENUS[target_lang_name]["menu"], (
                f"언어 변경 반영 실패: 기대 {target_lang_name}"
            )
            logger.info(f"언어 변경 확인: {target_label} UI 반영됨")

            self.page.logout()
            self.page.relogin(test_user["pw"])

            self.page.open_profile_menu()
            time.sleep(0.5)
            profile_texts = self.page.get_profile_menu_texts()
            assert profile_texts == MainPage.LOCALE_PROFILE_MENUS[target_lang_name]["menu"], (
                f"언어 설정 유지 실패: 기대 {target_lang_name}"
            )

            logger.info(f"재로그인 후 언어 유지 확인: {target_label}")
            logger.info("언어 변경 유지 테스트 성공")
        finally:
            try:
                restored = self.page.ensure_korean_language(password=test_user["pw"])
                if restored:
                    logger.info("테스트 종료: UI 언어를 한국어로 복원했습니다.")
                else:
                    logger.info("테스트 종료: UI 언어가 이미 한국어입니다.")
            except Exception:
                logger.warning("테스트 종료: 한국어 복원 실패", exc_info=True)


@allure.severity(allure.severity_level.TRIVIAL)
@allure.feature("메인 화면")
@allure.story("사이드탭 대화 기능")
class TestMainChatHistory:
    """
    MN-004~008: 사이드탭 대화 기록 기능 테스트

    사전조건: chat_hrefs fixture가 클래스 시작 시 대화 3개 생성
    각 테스트는 logged_in_driver(새 브라우저)로 독립 실행
    대화 찾기: 제목 '테스트 메시지'인 첫 항목을 find_first_chat_by_title로 감지
              (이전 테스트가 제목 변경·삭제해도 남은 대화를 자동 선택)
    """

    @pytest.fixture(autouse=True)
    def setup(self, logged_in_driver, chat_hrefs):
        """
        logged_in_driver → MainPage
        chat_hrefs로 setup에서 3개 생성됐는지 개수 assert
        """
        self.page = MainPage(logged_in_driver)
        assert len(chat_hrefs) >= 3, "사전조건 실패: 대화 기록 3개 미만"

    @allure.title("[MN-004] 대화 제목 수정 테스트")
    def test_MN_004(self):
        """
        MN-004: 대화 제목 수정

        검증 로직:
          1. open_rename_dialog('테스트 메시지')로 대화 찾기 + 케밥 → 이름 변경
          2. NEW_CHAT_TITLE 입력 후 ENTER 저장
          3. get_chat_title_by_href(chat_href)로 같은 href의 제목이 바뀌었는지 assert
             (href는 대화 고유 URL이라 제목 변경 후에도 동일 row 추적 가능)
        """
        _, chat_href = self.page.open_rename_dialog(MainPage.CHAT_MESSAGE)
        assert chat_href is not None, f"대화 목록에서 '{MainPage.CHAT_MESSAGE}' 제목을 찾지 못했습니다."

        self.page.fill_rename_input(MainPage.NEW_CHAT_TITLE)
        self.page.submit_rename_with_enter()

        updated_title = self.page.get_chat_title_by_href(chat_href)
        assert updated_title == MainPage.NEW_CHAT_TITLE, (
            f"제목 수정 실패: 기대 '{MainPage.NEW_CHAT_TITLE}', 실제 '{updated_title}'"
        )
        logger.info(f"대화 제목 수정 확인: {MainPage.CHAT_MESSAGE} → {MainPage.NEW_CHAT_TITLE}")
        logger.info("대화 제목 수정 테스트 성공")

    @allure.title("[MN-005] 대화 제목(비정상 입력값) 테스트")
    def test_MN_005(self):
        """
        MN-005: 대화 제목 비정상 입력값 (공백)

        검증 로직:
          1. 제목 input을 clear_rename_input()으로 비움
          2. is_save_button_disabled()로 저장 버튼 disabled 속성 assert
          3. ESC로 수정 창 닫기 (부수 효과 없이 종료)
        """
        _, chat_href = self.page.open_rename_dialog(MainPage.CHAT_MESSAGE)
        assert chat_href is not None, f"대화 목록에서 '{MainPage.CHAT_MESSAGE}' 제목을 찾지 못했습니다."

        self.page.clear_rename_input()
        assert self.page.is_save_button_disabled(), (
            "제목 공백 입력 시 저장 버튼 비활성화 검증 실패"
        )

        self.page.close_rename_with_escape()
        logger.info("대화 제목(비정상 입력값) 테스트 성공")

    @allure.title("[MN-006] 대화 제목 수정 취소 테스트")
    def test_MN_006(self):
        """
        MN-006: 대화 제목 수정 취소

        검증 로직:
          1. 새 제목 입력 후 취소 버튼 클릭
          2. get_chat_title_by_href(chat_href)가 원래 CHAT_MESSAGE인지 assert
             (취소 시 서버·UI 모두 변경 반영 안 됨)
        """
        _, chat_href = self.page.open_rename_dialog(MainPage.CHAT_MESSAGE)
        assert chat_href is not None, f"대화 목록에서 '{MainPage.CHAT_MESSAGE}' 제목을 찾지 못했습니다."

        self.page.fill_rename_input(MainPage.NEW_CHAT_TITLE)
        assert self.page.click_cancel_button(), "제목 수정 창에서 취소 버튼을 찾지 못했습니다."

        self.page.wait_rename_dialog_closed()
        actual_title = self.page.get_chat_title_by_href(chat_href)
        assert actual_title == MainPage.CHAT_MESSAGE, (
            f"제목 수정 취소 실패: 기대 '{MainPage.CHAT_MESSAGE}', 실제 '{actual_title}'"
        )
        logger.info(f"대화 제목 수정 취소 확인: 제목 유지 '{MainPage.CHAT_MESSAGE}'")
        logger.info("대화 제목 수정 취소 테스트 성공")

    @allure.title("[MN-007] 대화 삭제 기능 테스트")
    def test_MN_007(self):
        """
        MN-007: 대화 삭제

        검증 로직:
          1. find_first_chat_by_title로 대상 row·href 확보
          2. 케밥 메뉴 2번째 항목(삭제) 클릭 → 확인(containedError) 클릭
          3. 스낵바 표시 + 목록에서 href 제거 확인 (텍스트는 다국어 무관)
        """
        target_row, chat_href = self.page.find_first_chat_by_title(MainPage.CHAT_MESSAGE)
        assert target_row is not None, f"대화 목록에서 '{MainPage.CHAT_MESSAGE}' 제목을 찾지 못했습니다."

        menu_items = self.page.open_kebab_menu(target_row)
        assert len(menu_items) >= 2, "케밥 메뉴 항목을 찾지 못했습니다."
        self.page.click_delete_menu(menu_items)
        self.page.confirm_delete()

        try:
            self.page.wait_snackbar_visible()
        except TimeoutException:
            assert False, "삭제 기능 실패: 삭제 완료 알림이 표시되지 않았습니다."

        try:
            self.page.wait_chat_removed(chat_href)
        except TimeoutException:
            assert False, "삭제 기능 실패: 삭제했으나 대화가 목록에 남아 있습니다."

        logger.info(f"대화 삭제 확인: 알림 표시 및 목록에서 제거됨 ({chat_href})")
        logger.info("대화 삭제 테스트 성공")

    @allure.title("[MN-008] 대화 삭제 확인 팝업의 취소 기능 테스트")
    def test_MN_008(self):
        """
        MN-008: 대화 삭제 취소

        검증 로직:
          1. 삭제 확인 팝업까지 연 뒤 취소 버튼 클릭
          2. chat_href in get_all_chat_hrefs()로 목록에 남아 있는지 assert
          3. get_chat_title_by_href(chat_href)가 CHAT_MESSAGE인지 assert
             (삭제 확정 전 취소이므로 href·제목 모두 유지)
        """
        target_row, chat_href = self.page.find_first_chat_by_title(MainPage.CHAT_MESSAGE)
        assert target_row is not None, f"대화 목록에서 '{MainPage.CHAT_MESSAGE}' 제목을 찾지 못했습니다."

        menu_items = self.page.open_kebab_menu(target_row)
        assert len(menu_items) >= 2, "케밥 메뉴 항목을 찾지 못했습니다."
        self.page.click_delete_menu(menu_items)

        self.page.wait_delete_confirm_dialog()
        assert self.page.click_cancel_button(), "삭제 확인 팝업에서 취소 버튼을 찾지 못했습니다."
        self.page.wait_delete_confirm_dialog_closed()

        assert chat_href in self.page.get_all_chat_hrefs(), (
            "삭제 취소 실패: 대화가 목록에서 제거되었습니다."
        )

        actual_title = self.page.get_chat_title_by_href(chat_href)
        assert actual_title == MainPage.CHAT_MESSAGE, (
            f"삭제 취소 후 제목 불일치: 기대 '{MainPage.CHAT_MESSAGE}', 실제 '{actual_title}'"
        )

        logger.info(f"대화 삭제 취소 확인: 목록에 유지됨 ({chat_href})")
        logger.info("대화 삭제 확인 팝업 취소 테스트 성공")
