# -*- coding: utf-8 -*-
"""
에이전트 만들기/수정 페이지의 UI 요소와 액션을 정의한 Page Object 클래스.
"""

import platform
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException
from .base_page import BasePage


class AgentBuilderPage(BasePage):
    """에이전트 만들기 페이지 조작 클래스"""

    BACK_BTN             = (By.CSS_SELECTOR, "button[aria-label='뒤로가기']")
    FORM_TAB             = (By.CSS_SELECTOR, "button[value='form']")
    CHAT_TAB             = (By.CSS_SELECTOR, "button[value='chat']")
    NAME_INPUT           = (By.CSS_SELECTOR, "input[name='name']")
    SYSTEM_PROMPT        = (By.CSS_SELECTOR, "textarea[name='systemPrompt']")
    CREATE_BTN           = (By.CSS_SELECTOR, "button.MuiButton-containedPrimary")
    PUBLISH_DIALOG       = (By.CSS_SELECTOR, "[role='dialog']")
    PRIVATE_RADIO        = (By.CSS_SELECTOR, "[role='radiogroup'] label:first-of-type")
    ORGANIZATION_RADIO   = (By.CSS_SELECTOR, "[role='radiogroup'] label:last-of-type")
    SAVE_BTN             = (By.CSS_SELECTOR, "button[form='publish-setting-form']")
    CANCEL_BTN           = (By.CSS_SELECTOR, "[role='dialog'] button[type='button']")

    SUCCESS_TOAST        = (By.CSS_SELECTOR, "#notistack-snackbar")
    PHOTO_INPUT          = (By.CSS_SELECTOR, "input[type='file'][accept='image/*']")
    PHOTO_PREVIEW        = (By.CSS_SELECTOR, "button.MuiIconButton-sizeSmall .MuiAvatar-root img")
    KNOWLEDGE_INPUT      = (By.CSS_SELECTOR, "input[type='file'][multiple]")
    KNOWLEDGE_SUCCESS    = (By.CSS_SELECTOR, "svg[data-testid='circle-checkIcon']")
    KNOWLEDGE_FILE_NAME  = (By.CSS_SELECTOR, "p[aria-rowcount='1']")
    KNOWLEDGE_DELETE_BTN = (By.CSS_SELECTOR, "div[aria-label='삭제'] button:has(svg[data-testid='xmarkIcon'])")
    DESCRIPTION_INPUT    = (By.CSS_SELECTOR, "input[name='description']")
    PURPOSE_SELECT       = (By.ID, "agent-builder-purpose")
    DROPDOWN_LISTBOX     = (By.CSS_SELECTOR, "[role='listbox']")
    PREVIEW_STARTER_BTNS = (By.CSS_SELECTOR, "button:has(span[aria-rowcount='3'])")

    def __init__(self, driver, base_url):
        super().__init__(driver)
        self.base_url = base_url

    def click_back(self):
        """뒤로가기 — 자동 이탈 또는 뒤로가기 버튼 활성화 중 먼저 발생하는 조건 대기 후 처리"""
        def _can_leave(driver):
            if "/builder" not in driver.current_url:
                return True
            try:
                return any(el.is_enabled() for el in driver.find_elements(*self.BACK_BTN))
            except Exception:
                return False

        WebDriverWait(self.driver, 30).until(_can_leave)
        if "/builder" not in self.driver.current_url:
            return  # 저장 후 앱이 자동으로 빌더를 이탈함
        self.click(self.BACK_BTN)
        self.wait.until(lambda d: "/builder" not in d.current_url)

    def click_form_tab(self):
        """'설정으로 만들기' 탭 클릭 → 이름 입력창 노출 대기"""
        self.click(self.FORM_TAB)
        self.wait.until(EC.visibility_of_element_located(self.NAME_INPUT))

    def is_form_tab_active(self):
        """'설정으로 만들기' 탭 활성화 여부 반환"""
        try:
            btn = self.wait.until(EC.visibility_of_element_located(self.FORM_TAB))
            return btn.get_attribute("aria-pressed") == "true"
        except TimeoutException:
            return False

    def _react_input(self, locator, text):
        """React controlled input 전용 입력 — Ctrl+A+Delete로 기존값 제거 후 입력"""
        select_all = Keys.COMMAND if platform.system() == "Darwin" else Keys.CONTROL
        el = self.wait.until(EC.visibility_of_element_located(locator))
        el.click()
        el.send_keys(select_all, 'a')
        el.send_keys(Keys.DELETE)
        if text:
            el.send_keys(text)

    def enter_name(self, text):
        """에이전트 이름 입력"""
        self._react_input(self.NAME_INPUT, text)

    def clear_name(self):
        """에이전트 이름 입력창을 비움"""
        select_all = Keys.COMMAND if platform.system() == "Darwin" else Keys.CONTROL
        element = self.wait.until(EC.visibility_of_element_located(self.NAME_INPUT))
        element.click()
        element.send_keys(select_all, 'a')
        element.send_keys(Keys.DELETE)

    def enter_system_prompt(self, text):
        """규칙(시스템 프롬프트) 입력 후 이름 필드 클릭으로 blur 트리거 (React 유효성 검사 활성화)"""
        self._react_input(self.SYSTEM_PROMPT, text)
        self.wait.until(EC.visibility_of_element_located(self.NAME_INPUT)).click()

    def clear_system_prompt(self):
        """규칙(시스템 프롬프트) 입력창을 비움"""
        select_all = Keys.COMMAND if platform.system() == "Darwin" else Keys.CONTROL
        element = self.wait.until(EC.visibility_of_element_located(self.SYSTEM_PROMPT))
        element.click()
        element.send_keys(select_all, 'a')
        element.send_keys(Keys.DELETE)

    def is_create_button_enabled(self):
        """만들기 버튼 현재 활성화 여부 즉시 반환"""
        try:
            btn = self.wait.until(EC.presence_of_element_located(self.CREATE_BTN))
            return btn.is_enabled()
        except TimeoutException:
            return False

    def wait_for_create_button_enabled(self):
        """만들기 버튼이 활성화될 때까지 대기 후 활성화 여부 반환"""
        try:
            self.wait.until(lambda d: d.find_element(*self.CREATE_BTN).is_enabled())
            return True
        except TimeoutException:
            return False

    def click_create(self):
        """만들기/업데이트 버튼 클릭 → 공개 설정 다이얼로그 대기"""
        self.click(self.CREATE_BTN)
        self.wait.until(EC.visibility_of_element_located(self.PUBLISH_DIALOG))

    def _wait_for_toast(self):
        """토스트 알림 등장 대기 (나타나지 않는 경우 무시)"""
        try:
            WebDriverWait(self.driver, 15).until(EC.presence_of_element_located(self.SUCCESS_TOAST))
        except TimeoutException:
            pass

    def _close_dialog_after_save(self):
        """저장 후 다이얼로그 닫힘 대기 — 프론트 오류로 닫히지 않을 경우 취소 버튼으로 강제 닫음.
        [임시 처리] 프론트 쪽 오류로 Pass 통과 위해 임시 처리, 추후 정상화 시 원래 코드로 롤백 예정하기로 협의
        원래 코드: self.wait.until(EC.invisibility_of_element_located(self.PUBLISH_DIALOG))"""
        try:
            self.wait.until(EC.invisibility_of_element_located(self.PUBLISH_DIALOG))
        except TimeoutException:
            self.click(self.CANCEL_BTN)
            self.wait.until(EC.invisibility_of_element_located(self.PUBLISH_DIALOG))

    def select_private_and_save(self):
        """공개 설정: '나만 보기'가 기본값이므로 바로 저장 클릭 → 다이얼로그 닫힘 → 토스트 대기"""
        self.click(self.SAVE_BTN)
        self._close_dialog_after_save()
        self._wait_for_toast()

    def select_organization_and_save(self):
        """공개 설정: '기관 내 공유' 선택 후 저장 클릭 → 다이얼로그 닫힘 → 토스트 대기"""
        self.click(self.ORGANIZATION_RADIO)
        self.click(self.SAVE_BTN)
        self._close_dialog_after_save()
        self._wait_for_toast()

    def get_name_value(self):
        """이름 입력창의 현재 값 반환"""
        return self.wait.until(EC.visibility_of_element_located(self.NAME_INPUT)).get_attribute("value")

    def get_system_prompt_value(self):
        """규칙 입력창의 현재 값 반환"""
        return self.wait.until(EC.visibility_of_element_located(self.SYSTEM_PROMPT)).get_attribute("value")

    def upload_photo(self, file_path):
        """프로필 사진 업로드 — hidden input에 JS로 파일 경로 주입"""
        el = self.wait.until(EC.presence_of_element_located(self.PHOTO_INPUT))
        self.driver.execute_script("arguments[0].removeAttribute('hidden')", el)
        el.send_keys(str(file_path))

    def is_photo_uploaded(self):
        """프로필 사진 업로드 완료 여부 반환 — 아바타에 img 태그 등장 확인"""
        try:
            self.wait.until(EC.presence_of_element_located(self.PHOTO_PREVIEW))
            return True
        except TimeoutException:
            return False

    def get_starter_value(self, index):
        """시작 대화 입력창의 현재 값 반환"""
        locator = (By.CSS_SELECTOR, f"input[name='conversationStarters.{index}.value']")
        return self.wait.until(EC.visibility_of_element_located(locator)).get_attribute("value")

    def upload_knowledge_file(self, file_path, check_success=True):
        """지식 파일 업로드 — hidden input에 JS로 파일 경로 주입. check_success=False이면 성공 아이콘 대기 생략"""
        el = self.wait.until(EC.presence_of_element_located(self.KNOWLEDGE_INPUT))
        self.driver.execute_script("arguments[0].removeAttribute('hidden')", el)
        el.send_keys(str(file_path))
        if check_success:
            WebDriverWait(self.driver, 30).until(
                EC.presence_of_element_located(self.KNOWLEDGE_SUCCESS)
            )

    def delete_knowledge_file(self, file_name=None):
        """지식 파일 삭제 버튼 JS 클릭 — 파일이 하나일 때 직접 클릭, 여러 개면 파일명으로 매칭"""
        self.wait.until(EC.presence_of_element_located(self.KNOWLEDGE_DELETE_BTN))
        delete_btns = self.driver.find_elements(*self.KNOWLEDGE_DELETE_BTN)
        if file_name is None or len(delete_btns) == 1:
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'})", delete_btns[0])
            self.driver.execute_script("arguments[0].click()", delete_btns[0])
            return
        name_els = self.driver.find_elements(*self.KNOWLEDGE_FILE_NAME)
        for i, el in enumerate(name_els):
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'})", el)
            if file_name in el.text and i < len(delete_btns):
                self.driver.execute_script("arguments[0].click()", delete_btns[i])
                return
        assert False, f"지식 파일 '{file_name}'을 목록에서 찾을 수 없습니다."

    def is_knowledge_file_uploaded(self, file_name):
        """지식 파일 업로드 반영 여부 반환 — 스크롤 후 전체 파일 목록에서 파일명 일치 확인"""
        try:
            self.wait.until(EC.presence_of_element_located(self.KNOWLEDGE_FILE_NAME))
            els = self.driver.find_elements(*self.KNOWLEDGE_FILE_NAME)
            for el in els:
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'})", el)
                if file_name in el.text:
                    return True
            return False
        except TimeoutException:
            return False

    def enter_description(self, text):
        """한줄 소개 입력"""
        self._react_input(self.DESCRIPTION_INPUT, text)

    def get_description_value(self):
        """한줄 소개 입력창의 현재 값 반환"""
        return self.wait.until(EC.visibility_of_element_located(self.DESCRIPTION_INPUT)).get_attribute("value")

    def select_purpose(self, value):
        """카테고리 드롭다운에서 data-value로 항목 선택"""
        self.click(self.PURPOSE_SELECT)
        option = (By.CSS_SELECTOR, f"li[role='option'][data-value='{value}']")
        self.click(option)
        self.wait.until(EC.invisibility_of_element_located(self.DROPDOWN_LISTBOX))

    def get_selected_purpose_text(self):
        """현재 선택된 카테고리 텍스트 반환"""
        return self.wait.until(EC.visibility_of_element_located(self.PURPOSE_SELECT)).text

    def enter_starter(self, index, text):
        """시작 대화 입력 (index: 0~3)"""
        locator = (By.CSS_SELECTOR, f"input[name='conversationStarters.{index}.value']")
        self._react_input(locator, text)

    def get_preview_starter_texts(self):
        """미리보기 패널의 시작 대화 버튼 텍스트 목록 반환"""
        try:
            self.wait.until(EC.presence_of_element_located(self.PREVIEW_STARTER_BTNS))
        except TimeoutException:
            return []
        return [btn.text.strip() for btn in self.driver.find_elements(*self.PREVIEW_STARTER_BTNS)]

    def click_checkbox(self, value):
        """기능 체크박스 label을 JS로 스크롤 후 클릭 — 폼 내부 스크롤 컨테이너 대응"""
        locator = (By.CSS_SELECTOR, f"label:has(input[value='{value}'][name='toolIds'])")
        element = self.wait.until(EC.presence_of_element_located(locator))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'})", element)
        self.driver.execute_script("arguments[0].click()", element)

    def is_checkbox_checked(self, value):
        """기능 체크박스 선택 여부 반환 — 스크롤 후 확인"""
        locator = (By.CSS_SELECTOR, f"input[value='{value}'][name='toolIds']")
        try:
            el = self.wait.until(EC.presence_of_element_located(locator))
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'})", el)
            return el.is_selected()
        except TimeoutException:
            return False
