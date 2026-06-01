"""
Helpy Chat 메인 화면 Page Object.

test_main.py에서의 UI 조작은 이 클래스에 위임

구성:
  - MN-001: AI 모델 변경
  - MN-002~003: 언어 설정 변경·유지
  - MN-004~008: 사이드탭 대화 기록 (제목 수정·삭제)
  - chat_hrefs fixture: MN-004~008 사전조건 (대화 3개 생성)
"""

import random
import time

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.expected_conditions import visibility_of_any_elements_located
from selenium.webdriver.support.ui import WebDriverWait

from .base_page import BasePage


class MainPage(BasePage):
    """메인 화면 설정 변경 및 사이드탭 대화 기록 조작 클래스"""

    # -------------------------------------------------------------------------
    # 테스트 데이터 / 기대값 상수 (test_main.py assert에서도 참조)
    # -------------------------------------------------------------------------
    CHAT_MESSAGE = "테스트 메시지"          # 대화 생성·검색 시 사용하는 기본 메시지
    NEW_CHAT_TITLE = "변경 테스트"          # 제목 수정 시 입력값 (MN-004, MN-006)

    # -------------------------------------------------------------------------
    # 사이드탭 대화 목록 Locator (MN-004~008)
    # -------------------------------------------------------------------------
    CHAT_LIST = "ul[data-testid='virtuoso-item-list']"
    CHAT_ROW = f"{CHAT_LIST} a.MuiListItemButton-root"
    TITLE_IN_ROW = ".MuiListItemText-root p"

    # -------------------------------------------------------------------------
    # 메인화면 채팅 입력란, 메인화면 이동(로고) 버튼 Locator (chat_hrefs 사전조건, MN-004~008)
    # -------------------------------------------------------------------------
    CHAT_INPUT = (By.CSS_SELECTOR, "textarea[name='input']")
    HOME_AVATAR = (By.CSS_SELECTOR, "a[href='/ai-helpy-chat']")

    # -------------------------------------------------------------------------
    # AI 모델 선택, 모델 설명 텍스트 Locator (MN-001)
    # -------------------------------------------------------------------------
    MODEL_CHEVRON = (By.CSS_SELECTOR, "svg[data-icon='chevron-down']")
    MODEL_MENU_ITEMS = (By.CSS_SELECTOR, "ul[role='menu'] li")
    MODEL_DESCRIPTION = (By.CSS_SELECTOR, "div.MuiContainer-root p.MuiTypography-body1")

    # -------------------------------------------------------------------------
    # 프로필·언어 설정 Locator (MN-002, MN-003)
    # -------------------------------------------------------------------------
    PROFILE_ICON = (By.CSS_SELECTOR, "button.MuiAvatar-root")
    SIDEBAR_ITEMS = (By.CSS_SELECTOR, "ul.MuiList-root li.MuiListItem-root")
    PROFILE_MENU_ITEMS = (By.CSS_SELECTOR, "[data-elice-user-profile-content='true'] .MuiListItemButton-root")
    LANG_SETTING_MENU = (By.CSS_SELECTOR, "[data-menu-id='locale_setting']")
    PASSWORD_INPUT = (By.CSS_SELECTOR, "input[name='password']")
    LOGIN_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")

    # -------------------------------------------------------------------------
    # 대화 제목 수정·삭제 Locator (MN-004~008)
    # -------------------------------------------------------------------------
    RENAME_INPUT = (By.CSS_SELECTOR, "input[name='name']")
    SAVE_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")
    CONFIRM_DELETE_BUTTON = (By.CSS_SELECTOR, "button.MuiButton-containedError")
    SNACKBAR = (By.CSS_SELECTOR, "#notistack-snackbar")
    KEBAB_MENU = (By.CSS_SELECTOR, "ul[role='menu'] li")

    # MN-001: 모델별 설명 문구 (한글, 영어 버전)
    MODEL_DESCRIPTIONS = {
        "Helpy Pro Agent": [
            "검색이나 앱 등 다양한 도구를 함께 활용하여 수업 계획, 프로젝트 관리, 학교·사무 업무 정리를 지원하는 업무 중심 AI 비서입니다.",
            "Task-oriented assistant that can also use tools (such as search or apps) to support lesson planning, project management, and organizing school or office work.",
        ],
        "Helpy Edu": [
            "학습 과정에서 새로운 개념을 단계적으로 안내하고, 퀴즈를 활용한 이해도 점검을 통해 과제 수행과 시험 준비, 자기주도 학습을 안정적으로 지원하는 교육 특화 AI 모델입니다.",
            "Education-focused model that excels at guided learning by providing step-by-step explanations and frequent quizzes to support effective study.",
        ],
    }

    # MN-002, MN-003: 언어별 프로필 메뉴 기대 텍스트 (현재 언어 판별·검증용)
    LOCALE_PROFILE_MENUS = {
        "English (United States)": {
            "label": "영어",
            "menu": ["Account Management", "Payment History", "Language Settings", "Customer Center", "Logout"],
        },
        "한국어(대한민국)": {
            "label": "한국어",
            "menu": ["계정 관리", "결제 내역", "언어 설정", "고객 센터", "로그아웃"],
        },
        "ไทย (ไทย)": {
            "label": "태국어",
            "menu": ["การจัดการบัญชี", "ประวัติการชำระเงิน", "การตั้งค่าภาษา", "ศูนย์บริการลูกค้า", "ออกจากระบบ"],
        },
        "日本語 (日本)": {
            "label": "일본어",
            "menu": ["アカウント管理", "決済履歴", "言語設定", "カスタマーセンター", "ログアウト"],
        },
    }

    # MN-002, MN-003: 언어 선택 팝업에서 옵션 클릭 순서
    LANG_INDICES = {
        "English (United States)": 0,
        "한국어(대한민국)": 1,
        "ไทย (ไทย)": 2,
        "日本語 (日本)": 3,
    }

    def __init__(self, driver):
        """
        MainPage 초기화.
        BasePage의 wait(10초)를 5초로 덮어씀(5초만 기다렸을 때 안 되면 안된다고 봐도 될 것 같음)
        """
        super().__init__(driver)
        self.wait = WebDriverWait(driver, 5)

    # =========================================================================
    # MN-001: AI 모델 변경
    # =========================================================================

    def _get_model_button(self):
        """
        AI 모델 선택 드롭다운 버튼 WebElement 반환
        chevron SVG의 부모 button을 JS로 찾음
        사용처: get_current_model_name, switch_to_other_model 메서드에서 사용
        """
        svg = self.wait.until(EC.presence_of_element_located(self.MODEL_CHEVRON))
        return self.driver.execute_script("return arguments[0].closest('button')", svg)

    def get_current_model_name(self):
        """
        화면 상단에 표시된 현재 AI 모델명 반환 (예: "Helpy Pro Agent")
        사용 TC: MN-001 — 모델 전환 후 이름이 바뀌었는지 assert
        """
        model_button = self._get_model_button()
        return model_button.find_element(By.CSS_SELECTOR, "p").text

    def switch_to_other_model(self):
        """
        현재 모델과 반대 모델로 전환
        Helpy Pro Agent ↔ Helpy Edu
        사용 TC: MN-001
        반환: 전환한 대상 모델명 문자열을 assert 기대값으로 사용
        """
        current_model = self.get_current_model_name()
        target = "Helpy Edu" if current_model == "Helpy Pro Agent" else "Helpy Pro Agent"

        model_button = self._get_model_button()
        model_button.click()

        items = self.wait.until(EC.presence_of_all_elements_located(self.MODEL_MENU_ITEMS))
        for item in items:
            if item.text == target:
                item.click()
                break

        return target

    def get_model_description(self):
        """
        모델 전환 후 메인 영역에 표시되는 모델 설명 텍스트 반환
        사용 TC: MN-001 — MODEL_DESCRIPTIONS와 일치하는지 assert
        """
        desc_element = self.wait.until(EC.visibility_of_element_located(self.MODEL_DESCRIPTION))
        return desc_element.text.strip()

    # =========================================================================
    # MN-002~003: 언어 설정
    # =========================================================================

    def open_profile_menu(self):
        """
        우측 상단 프로필(아바타) 버튼 클릭 → 프로필 메뉴 열기.
        사용 TC: MN-002, MN-003
        """
        profile_btn = self.wait.until(EC.element_to_be_clickable(self.PROFILE_ICON))
        profile_btn.click()
        time.sleep(0.5)

    def close_profile_menu(self):
        """
        프로필 메뉴 닫기 (ESC).
        메뉴가 열린 상태에서 아바타 native click 시 MuiBackdrop-invisible에 가로막히므로 ESC 사용.
        사용 TC: MN-002 — 프로필 메뉴 검증 후 정리
        """
        self.driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
        time.sleep(0.3)

    def open_language_settings(self):
        """
        프로필 메뉴가 열린 상태에서 '언어 설정' 항목 클릭.
        사용 TC: MN-002, MN-003
        전제: open_profile_menu()로 프로필 메뉴가 이미 열려 있어야 함
        """
        lang_setting_menu = self.wait.until(EC.element_to_be_clickable(self.LANG_SETTING_MENU))
        lang_setting_menu.click()
        time.sleep(0.5)

    def select_language(self, lang_name):
        """
        언어 선택 팝업에서 lang_name에 해당하는 언어 클릭.
        사용 TC: MN-002 (parametrize 4개 언어), MN-003 (change_to_random_other_language)
        lang_name: LOCALE_PROFILE_MENUS 키 (예: "한국어(대한민국)")
        """
        target_idx = self.LANG_INDICES[lang_name]
        self.wait.until(visibility_of_any_elements_located((By.CSS_SELECTOR, "div[role='presentation']")))
        popovers = self.driver.find_elements(By.CSS_SELECTOR, "div[role='presentation']")
        lang_options = popovers[-1].find_elements(By.CSS_SELECTOR, ".MuiMenu-list [role='button']")
        lang_options[target_idx].click()

    def dismiss_overlays(self):
        """
        언어 변경 후 남은 MUI backdrop과 ESC로 오버레이 닫기.
        MuiBackdrop-invisible 포함 — native click 가로막는 backdrop까지 제거.
        사용 TC: MN-002 — 언어 선택 후 사이드바/프로필 메뉴 텍스트 검증 전 정리
        """
        body = self.driver.find_element(By.TAG_NAME, "body")
        for _ in range(5):
            backdrops = self.driver.find_elements(By.CSS_SELECTOR, "div.MuiBackdrop-root")
            if not backdrops:
                break
            for backdrop in reversed(backdrops):
                self.driver.execute_script("arguments[0].click();", backdrop)
            time.sleep(0.3)
            body.send_keys(Keys.ESCAPE)
            time.sleep(0.3)

        try:
            self.wait.until(
                lambda d: len(d.find_elements(By.CSS_SELECTOR, "div.MuiBackdrop-root")) == 0
            )
        except TimeoutException:
            pass

    def get_sidebar_texts(self):
        """
        좌측 사이드바 메뉴 항목 텍스트 목록 반환 (새 대화, 검색, 도구, ...)
        사용 TC: MN-002 — 언어별 사이드바 텍스트 assert
        """
        sidebar_elements = self.driver.find_elements(*self.SIDEBAR_ITEMS)
        return [el.text.strip() for el in sidebar_elements]

    def get_profile_menu_texts(self):
        """
        프로필 드롭다운 메뉴 항목 텍스트 목록 반환.
        사용 TC: MN-002, MN-003 — 언어별 프로필 메뉴 assert / 현재 언어 판별
        전제: 프로필 메뉴가 열린 상태
        """
        profile_menu_elements = self.driver.find_elements(*self.PROFILE_MENU_ITEMS)
        return [el.text.strip() for el in profile_menu_elements]

    def detect_current_language(self):
        """
        프로필 메뉴 텍스트를 LOCALE_PROFILE_MENUS와 비교해 현재 언어 판별
        사용 TC: MN-003
        반환: (lang_name, label) — 매칭 실패 시 (None, None)
        전제: 프로필 메뉴가 열린 상태
        """
        profile_texts = self.get_profile_menu_texts()
        for lang_name, data in self.LOCALE_PROFILE_MENUS.items():
            if profile_texts == data["menu"]:
                return lang_name, data["label"]
        return None, None

    def change_to_random_other_language(self):
        """
        현재 언어가 아닌 다른 언어를 랜덤 선택해 변경
        사용 TC: MN-003 — 로그아웃·재로그인 후에도 언어 유지 검증용
        반환: current_lang_name, current_label, target_lang_name, target_label
        전제: 프로필 메뉴가 열린 상태 detect_current_language 호출 전 open_profile_menu 필요
        """
        current_lang_name, current_label = self.detect_current_language()
        other_lang_names = [n for n in self.LOCALE_PROFILE_MENUS if n != current_lang_name]
        target_lang_name = random.choice(other_lang_names)
        target_label = self.LOCALE_PROFILE_MENUS[target_lang_name]["label"]

        self.open_language_settings()
        self.select_language(target_lang_name)
        time.sleep(1.0)

        return current_lang_name, current_label, target_lang_name, target_label

    KOREAN_LANG_NAME = "한국어(대한민국)"

    def ensure_korean_language(self, password=None):
        """
        현재 UI 언어가 한국어가 아니면 한국어로 복원.
        MN-003 등 공유 계정 언어 설정 테스트 후 후속 테스트를 위해 사용.
        password: 로그인 화면에 있을 때 재로그인에 사용 (선택)
        """
        if password:
            password_fields = self.driver.find_elements(*self.PASSWORD_INPUT)
            if password_fields and password_fields[0].is_displayed():
                self.relogin(password)

        self.dismiss_overlays()
        self.open_profile_menu()
        time.sleep(0.5)

        current_lang_name, _ = self.detect_current_language()
        if current_lang_name == self.KOREAN_LANG_NAME:
            self.close_profile_menu()
            return False

        self.open_language_settings()
        self.select_language(self.KOREAN_LANG_NAME)
        time.sleep(1.0)
        self.dismiss_overlays()
        self.close_profile_menu()
        return True

    def logout(self):
        """
        프로필 메뉴 → 로그아웃 클릭 로그인 화면(비밀번호 입력)으로 이동
        사용 TC: MN-003
        backdrop이 남아 있으면 닫고 프로필 메뉴가 닫혀 있으면 다시 연 뒤 로그아웃
        """
        backdrops = self.driver.find_elements(By.CSS_SELECTOR, "div.MuiBackdrop-root")
        if backdrops:
            backdrops[-1].click()
            time.sleep(0.3)

        profile_menu_elements = self.driver.find_elements(*self.PROFILE_MENU_ITEMS)
        if len(profile_menu_elements) < 5:
            self.open_profile_menu()
            profile_menu_elements = self.driver.find_elements(*self.PROFILE_MENU_ITEMS)

        logout_btn = self.wait.until(EC.element_to_be_clickable(profile_menu_elements[-1]))
        logout_btn.click()

    def relogin(self, password):
        """
        로그아웃 후 비밀번호만 입력해 재로그인
        사용 TC: MN-003 — 언어 설정 유지 확인을 위해 재로그인
        """
        password_field = self.wait.until(EC.element_to_be_clickable(self.PASSWORD_INPUT))
        password_field.clear()
        password_field.send_keys(password)
        login_btn = self.wait.until(EC.element_to_be_clickable(self.LOGIN_BUTTON))
        login_btn.click()
        self.wait.until(EC.url_contains("ai-helpy-chat"))

    # =========================================================================
    # 사전조건: 대화 기록 생성 (chat_hrefs fixture)
    # =========================================================================

    def create_chat_histories(self, count=3):
        """
        메시지 전송 → 홈 이동을 반복해 사이드탭 대화 기록 count개 생성
        사용처: test_main.py chat_hrefs fixture (TestMainChatHistory 클래스 시작 시 1회)
        반환: 생성된 대화 href 목록 (list[str]) — 각 대화를 고유 식별할 URL
        """
        hrefs = []
        for _ in range(count):
            chat_input = self.wait.until(EC.element_to_be_clickable(self.CHAT_INPUT))
            chat_input.send_keys(self.CHAT_MESSAGE)
            chat_input.send_keys(Keys.ENTER)
            time.sleep(2)

            home_btn = self.wait.until(EC.element_to_be_clickable(self.HOME_AVATAR))
            home_btn.click()
            time.sleep(1)

            self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, self.CHAT_LIST)))
            for row in self.driver.find_elements(By.CSS_SELECTOR, self.CHAT_ROW):
                title = row.find_element(By.CSS_SELECTOR, self.TITLE_IN_ROW).text.strip()
                href = row.get_attribute("href")
                if title == self.CHAT_MESSAGE and href not in hrefs:
                    hrefs.append(href)
                    break
        return hrefs

    # =========================================================================
    # MN-004~008: 사이드탭 대화 기록 — 조회
    # =========================================================================

    def find_first_chat_by_title(self, title):
        """
        사이드탭 목록 위에서부터 title과 일치하는 첫 대화 찾기
        사용 TC: MN-007, MN-008 (MN-004~006은 open_rename_dialog 내부에서 사용)
        반환: (row WebElement, href) — 없으면 (None, None)
        """
        self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, self.CHAT_LIST)))
        for row in self.driver.find_elements(By.CSS_SELECTOR, self.CHAT_ROW):
            row_title = row.find_element(By.CSS_SELECTOR, self.TITLE_IN_ROW).text.strip()
            if row_title == title:
                return row, row.get_attribute("href")
        return None, None

    def find_chat_row_by_href(self, chat_href):
        """
        href와 일치하는 대화 row 반환
        사용처: chat_hrefs fixture teardown — 사전 생성 대화 삭제
        반환: row WebElement — 없으면 None (이미 MN-007 등에서 삭제된 경우)
        """
        self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, self.CHAT_LIST)))
        for row in self.driver.find_elements(By.CSS_SELECTOR, self.CHAT_ROW):
            if row.get_attribute("href") == chat_href:
                return row
        return None

    def get_chat_title_by_href(self, chat_href):
        """
        특정 href 대화의 현재 제목 텍스트 반환
        사용 TC: MN-004 (수정 후) MN-006 (취소 후) MN-008 (삭제 취소 후)
        반환: 제목 str — 목록에 없으면 None
        """
        for row in self.driver.find_elements(By.CSS_SELECTOR, self.CHAT_ROW):
            if row.get_attribute("href") != chat_href:
                continue
            return row.find_element(By.CSS_SELECTOR, self.TITLE_IN_ROW).text.strip()
        return None

    def get_all_chat_hrefs(self):
        """
        사이드탭에 보이는 모든 대화 href 목록 반환
        사용 TC: MN-008 — 삭제 취소 후 대화가 목록에 남아 있는지 assert
        """
        return [
            row.get_attribute("href")
            for row in self.driver.find_elements(By.CSS_SELECTOR, self.CHAT_ROW)
        ]

    # =========================================================================
    # MN-004~008: 사이드탭 대화 기록 — 케밥 메뉴
    # =========================================================================

    def open_kebab_menu(self, target_row):
        """
        대화 행에 hover → ⋮(케밥) 버튼 클릭 → 메뉴 li 목록 반환
        사용 TC: MN-004~008 (open_rename_dialog, MN-007, MN-008)
        반환: menu_items (list) — [0]=이름 변경, [1]=삭제
        """
        ActionChains(self.driver).move_to_element(target_row).perform()
        time.sleep(0.3)
        kebab_btn = self.wait.until(
            lambda d: target_row.find_element(By.CSS_SELECTOR, ".menu-button button")
        )
        self.wait.until(EC.element_to_be_clickable(kebab_btn))
        kebab_btn.click()
        menu_items = self.wait.until(EC.visibility_of_all_elements_located(self.KEBAB_MENU))
        return menu_items

    def _click_rename_menu(self, menu_items):
        """
        케밥 메뉴 첫 번째 항목(이름 변경) 클릭 → 제목 수정 input 표시
        open_rename_dialog 내부 전용
        """
        inner_clickable = menu_items[0].find_element(By.CSS_SELECTOR, "span")
        self.wait.until(EC.element_to_be_clickable(inner_clickable))
        inner_clickable.click()

    def open_rename_dialog(self, title):
        """
        title과 일치하는 대화 → 케밥 → 이름 변경까지 한 번에 수행
        사용 TC: MN-004, MN-005, MN-006
        반환: (target_row, chat_href) — 대화 없으면 (None, None)
        """
        target_row, chat_href = self.find_first_chat_by_title(title)
        if target_row is None:
            return None, None
        menu_items = self.open_kebab_menu(target_row)
        self._click_rename_menu(menu_items)
        return target_row, chat_href

    # =========================================================================
    # MN-004~006: 대화 제목 수정
    # =========================================================================

    def fill_rename_input(self, text):
        """
        제목 수정 input에 Ctrl+A 후 text 입력 (잘못 사용한 것 인지 clear()가 잘 안되서 우회함)
        사용 TC: MN-004 (NEW_CHAT_TITLE) MN-006 (수정 후 취소)
        """
        rename_input = self.wait.until(EC.element_to_be_clickable(self.RENAME_INPUT))
        rename_input.click()
        rename_input.send_keys(Keys.CONTROL, "a")
        rename_input.send_keys(text)

    def clear_rename_input(self):
        """
        제목 수정 input 내용 전체 삭제 (공백 상태 만들기)
        사용 TC: MN-005 — 빈 제목일 때 저장 버튼 disabled 검증
        """
        rename_input = self.wait.until(EC.element_to_be_clickable(self.RENAME_INPUT))
        rename_input.click()
        rename_input.send_keys(Keys.CONTROL, "a")
        rename_input.send_keys(Keys.BACKSPACE)

    def submit_rename_with_enter(self):
        """
        제목 수정 input에서 ENTER → 저장 후 수정 창 닫힘 대기
        사용 TC: MN-004
        """
        rename_input = self.driver.find_element(*self.RENAME_INPUT)
        rename_input.send_keys(Keys.ENTER)
        self.wait.until(EC.invisibility_of_element_located(self.RENAME_INPUT))

    def is_save_button_disabled(self):
        """
        저장 버튼 disabled 속성 여부 반환
        사용 TC: MN-005 — 제목 공백 시 저장 불가 assert
        반환: True=비활성, False=활성
        """
        try:
            self.wait.until(
                lambda d: d.find_element(*self.SAVE_BUTTON).get_attribute("disabled") is not None
            )
        except TimeoutException:
            pass
        save_btn = self.driver.find_element(*self.SAVE_BUTTON)
        return save_btn.get_attribute("disabled") is not None

    def close_rename_with_escape(self):
        """
        ESC 키로 제목 수정 창 닫기
        사용 TC: MN-005 — 저장 버튼 검증 후 정리
        """
        self.driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)

    def wait_rename_dialog_closed(self):
        """
        제목 수정 input이 사라질 때까지 대기
        사용 TC: MN-006 — 취소 버튼 클릭 후 창 닫힘 확인
        """
        self.wait.until(EC.invisibility_of_element_located(self.RENAME_INPUT))

    def click_cancel_button(self):
        """
        취소 버튼 클릭 (제목 수정·삭제 확인 팝업 — 텍스트 무관, CSS/구조 기준).

        사용 TC: MN-006 (제목 수정 취소), MN-008 (삭제 확인 팝업 취소)
        """
        for rename_input in self.driver.find_elements(*self.RENAME_INPUT):
            if not rename_input.is_displayed():
                continue
            for xpath in (
                "./ancestor::div[@role='dialog'][1]",
                "./ancestor::form[1]",
                "./ancestor::*[.//button[@type='submit']][1]",
            ):
                try:
                    container = rename_input.find_element(By.XPATH, xpath)
                except Exception:
                    continue
                if self._click_cancel_in_container(container):
                    return True

        for dialog in self.driver.find_elements(By.CSS_SELECTOR, "div[role='dialog']"):
            if not dialog.is_displayed():
                continue
            if not any(
                el.is_displayed()
                for el in dialog.find_elements(*self.CONFIRM_DELETE_BUTTON)
            ):
                continue
            if self._click_cancel_in_container(dialog):
                return True

        return False

    def _click_cancel_in_container(self, container):
        """container 내 취소 버튼(type=button, containedError 제외) 클릭"""
        for btn in container.find_elements(By.CSS_SELECTOR, "button[type='button']"):
            if not btn.is_displayed() or not btn.is_enabled():
                continue
            if "MuiButton-containedError" in (btn.get_attribute("class") or ""):
                continue
            self.wait.until(EC.element_to_be_clickable(btn)).click()
            return True
        return False

    # =========================================================================
    # MN-007~008: 대화 삭제
    # =========================================================================

    def click_delete_menu(self, menu_items):
        """
        케밥 메뉴 두 번째 항목(삭제) 클릭 → 삭제 확인 팝업 표시
        사용 TC: MN-007, MN-008 (메뉴 순서 [0]=이름 변경, [1]=삭제)
        """
        delete_label = menu_items[1].find_element(By.CSS_SELECTOR, ".MuiListItemText-root p")
        self.wait.until(EC.element_to_be_clickable(delete_label))
        delete_label.click()

    def confirm_delete(self):
        """삭제 확인 팝업의 빨간 확인 버튼(containedError) 클릭 — MN-007"""
        confirm_btn = self.wait.until(EC.element_to_be_clickable(self.CONFIRM_DELETE_BUTTON))
        confirm_btn.click()

    def wait_delete_confirm_dialog(self):
        """
        삭제 확인 팝업(빨간 삭제 버튼)이 나타날 때까지 대기
        사용 TC: MN-008 — 취소 버튼 누르기 전 팝업 표시 확인
        """
        self.wait.until(EC.visibility_of_element_located(self.CONFIRM_DELETE_BUTTON))

    def wait_delete_confirm_dialog_closed(self):
        """
        삭제 확인 팝업이 닫힐 때까지 대기
        사용 TC: MN-008 — 취소 클릭 후 팝업 사라짐 확인
        """
        self.wait.until(EC.invisibility_of_element_located(self.CONFIRM_DELETE_BUTTON))

    def wait_snackbar_visible(self):
        """하단 스낵바(notistack) 표시 대기 — MN-007 (문구는 다국어 무관)"""
        self.wait.until(EC.visibility_of_element_located(self.SNACKBAR))

    def get_snackbar_text(self):
        """하단 스낵바 알림 텍스트 반환 (로그용)"""
        snackbar = self.wait.until(EC.visibility_of_element_located(self.SNACKBAR))
        return snackbar.text.strip()

    def wait_chat_removed(self, chat_href):
        """
        특정 href 대화가 사이드탭 목록에서 사라질 때까지 대기
        사용 TC: MN-007 — 삭제 후 목록에서 제거됐는지 assert
        """
        self.wait.until(
            lambda d: chat_href not in [
                row.get_attribute("href")
                for row in d.find_elements(By.CSS_SELECTOR, self.CHAT_ROW)
            ]
        )

    def delete_chat_by_href(self, chat_href):
        """
        href로 대화를 찾아 케밥 → 삭제 → 확인까지 수행
        사용처: chat_hrefs fixture teardown (TestMainChatHistory 클래스 종료 후 정리)
        반환: True=삭제함, False=목록에 없음 (삭제 테스트 때문에 하나 삭제된 것을 가정)
        """
        row = self.find_chat_row_by_href(chat_href)
        if row is None:
            return False
        menu_items = self.open_kebab_menu(row)
        self.click_delete_menu(menu_items)
        self.confirm_delete()
        try:
            self.wait_chat_removed(chat_href)
        except TimeoutException:
            pass
        return True

    def delete_chats_by_hrefs(self, hrefs):
        """
        href 목록에 해당하는 대화를 순서대로 삭제 (없는 href는 건너뜀)
        사용처: chat_hrefs fixture teardown
        반환: 실제 삭제한 대화 개수
        """
        deleted = 0
        for href in hrefs:
            if self.delete_chat_by_href(href):
                deleted += 1    # 실제로 삭제한 개수만 카운트
        return deleted

    def wait_for_sidebar_texts(self, expected_texts):
        """언어 변경 후 사이드바 항목 텍스트가 기대값과 일치할 때까지 대기"""
        def sidebar_matches(_driver):
            texts = self.get_sidebar_texts()
            if len(texts) < len(expected_texts):
                return False
            return texts[: len(expected_texts)] == expected_texts

        self.wait.until(sidebar_matches)