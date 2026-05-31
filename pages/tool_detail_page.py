# -*- coding: utf-8 -*-
"""
도구 - 세부 특기사항 페이지의 UI 요소와 액션을 정의한 Page Object 클래스.

구성:
  - TD-001: [도구 목록] 버튼 클릭 → 도구 목록 페이지 이동
  - TD-002: 수업 정보 입력 후 [다음으로] 이동
  - TD-003: 수업 정보 편집 이동 경로 비교
  - TD-004: 학생 정보 입력 해피케이스 (이름, 키워드, 요청사항, AI 생성)
  - TD-005: 추가 요청사항 글자 수 제한 검사 (201자 입력 시 200/200 고정)
  - TD-006: 추가 요청사항 입력 취소
  - TD-007: 학교급 변경 시 학년 유효 범위 초기화 여부 확인
  - TD-008~010: 학생 이름 검색 (전체/부분/결과 없음)
  - TD-011: 학생 추가 버튼 정상 동작 (새 입력 행, 이름/키워드/요청사항 편집 가능)
  - TD-012: 학생 정보 엑셀 업로드
  - TD-013: 생성 결과 받기 (엑셀 다운로드)
  - TD-014: 입력 내역 초기화
  - TD-015: 학생 선택 삭제
  - TD-016: 학생 선택 취소
"""

import glob
import os
import re
import time

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from .base_page import BasePage
from .tool_page import ToolPage


class ToolDetailPage(BasePage):
    """세부 특기사항 도구 페이지 조작 클래스"""

    TOOL_INDEX = 0  # 0번이 도구-세부 특기사항으로 가는 인덱스
    TOOLS_LIST_PATH = "/ai-helpy-chat/tools"    # 도구 목록 페이지 경로

    # TD-001: [도구 목록] 브레드크럼 링크 (temp UI — MuiLink + data-discover)
    TOOLS_LIST_LINK = (
        By.CSS_SELECTOR,
        "a.MuiLink-root[href='/ai-helpy-chat/tools'][data-discover='true']",
    )
    TOOLS_LIST_LINK_FALLBACK = (By.CSS_SELECTOR, "a[href='/ai-helpy-chat/tools']")

    # TD-002: 수업 정보 입력 탭
    TAB = (By.CSS_SELECTOR, "[role='tablist'] [role='tab']")  # 상단 탭 목록 (수업 정보 / 학생 정보)
    CLASS_INFO_TAB_NAME = "수업 정보 입력"  # 수업 정보 입력 탭 표시 이름
    STUDENT_INFO_TAB_NAME = "학생 정보 입력 및 생성"  # 학생 정보 탭 표시 이름
    FORM = (By.CSS_SELECTOR, "form#student_evaluation")  # 수업 정보 입력 폼
    SELECT_COMBOBOX = (By.CSS_SELECTOR, "form#student_evaluation div[role='combobox'].MuiSelect-select")  # 학교급, 학년 드롭다운
    LISTBOX_OPTION = "ul[role='listbox'] li[data-value='{}']"  # 드롭다운 옵션 CSS (data-value로 값 지정)
    SUBJECT_INPUT = (By.CSS_SELECTOR, "input[placeholder='과목을 선택해주세요. (직접 입력 가능)']")  # 과목 입력, 선택 필드
    UNIT_INPUT = (By.CSS_SELECTOR, "input[name='unit']")  # 단원 입력 필드
    NEXT_BUTTON = (By.CSS_SELECTOR, "button[type='submit'][form='student_evaluation']")  # [다음으로] 제출 버튼
    CONFIRM_DIALOG = (By.CSS_SELECTOR, "div[role='dialog']")  # 확인 팝업 (수정하기 등)
    MODIFY_BUTTON_TEXT = "수정하기"  # 기존 수업 정보 수정 시 팝업 버튼 텍스트
    CLASS_INFO_LABELS = ("학교급", "학년", "과목", "단원")  # 학생 정보 탭 상단 표시 라벨 목록
    CLASS_INFO_SCHOOL_PLACEHOLDER = "학교급을 선택해주세요."
    CLASS_INFO_GRADE_PLACEHOLDER = "학년을 선택해주세요."
    RESET_INPUT_HISTORY_BUTTON = (By.CSS_SELECTOR,"button:has(svg[data-testid='rotate-rightIcon'])")  # 상단 고정 [입력 내역 초기화] 버튼
    RESET_CONFIRM_BUTTON_TEXT = "초기화 하기"  # 초기화 확인 팝업 버튼 텍스트

    # TD-003: 학생 정보 탭 수업 정보 편집 아이콘
    EDIT_CLASS_INFO_BUTTON = (By.CSS_SELECTOR, "button:has(svg[data-testid='pen-to-squareIcon'])")  # 수업 정보 편집(연필) 아이콘 버튼

    # TD-004~006: 학생 정보 입력 (이름, 키워드, 요청사항 등)
    # 요청사항 textarea만 maxlength=200 → 이름 필드와 구분
    ADDITIONAL_REQUEST_FIELD = (By.CSS_SELECTOR,"td:has(textarea[maxlength='200']) p[role='button']")  # 요청사항 공란 클릭 대상 (편집 모드 진입)
    ADDITIONAL_REQUEST_TEXTAREA = (By.CSS_SELECTOR, "textarea[maxlength='200']")  # 요청사항 입력 textarea
    REQUEST_BUTTON = (By.CSS_SELECTOR,"td:has(textarea[maxlength='200']) button.MuiButton-sizeSmall")  # 요청사항 영역 저장/취소 버튼
    REQUEST_CHAR_COUNTER = (By.CSS_SELECTOR,"td:has(textarea[maxlength='200']) span.MuiTypography-caption")  # 요청사항 글자수 카운터 (예: 200/200)
    SAVE_BUTTON_TEXT = "저장"  # 저장 버튼 텍스트 (요청사항, 이름 등)
    CANCEL_BUTTON_TEXT = "취소"  # 취소 버튼 텍스트 (요청사항 편집)
    ADD_BUTTON_TEXT = "추가"  # 키워드 팝업 [추가] 버튼 텍스트

    # TD-004: 학생 정보 입력 (AI 로딩 스피너 — 첫 번째 학생 행 기준)
    STUDENT_ROW = "tr.MuiTableRow-root:has(td:nth-child(2) p[role='button'])"
    AI_LOADING_SPINNER = (By.CSS_SELECTOR, f"{STUDENT_ROW} td:nth-child(5) span.MuiCircularProgress-root")
    KEYWORD_CHIP_LABEL = (By.CSS_SELECTOR, "tr.MuiTableRow-root td:nth-child(3) .MuiChip-root span.MuiChip-label")
    KEYWORD_DIALOG_INPUT = (By.CSS_SELECTOR, "div[role='dialog'] input.MuiOutlinedInput-input[type='text']")
    KEYWORD_DIALOG_SAVE = (By.CSS_SELECTOR, "div[role='dialog'] button[type='submit']")

    # TD-008~010: 학생 검색
    STUDENT_SEARCH_INPUT = (By.CSS_SELECTOR, "input[placeholder='학생 이름 검색']")
    STUDENT_COUNT_TEXT = (By.CSS_SELECTOR,"div.MuiStack-root:has(input[placeholder='학생 이름 검색']) > p.MuiTypography-body2")
    STUDENT_NAME_PLACEHOLDER = "이름을 입력해주세요."
    SEARCH_NO_RESULT_TEXT = "검색 결과가 없습니다."  # empty state 타이틀 기대 문구 (TD-010)
    SEARCH_NO_RESULT_HINT = "입력한 검색어를 다시 확인해주세요."  # empty state 부가 안내 기대 문구 (TD-010)
    SEARCH_EMPTY_FOOTER_ROW = "tfoot tr.MuiTableRow-footer"  # 검색 결과 없음 UI가 표시되는 테이블 footer 행 (TD-010)
    SEARCH_EMPTY_IMAGE = (By.CSS_SELECTOR, f"{SEARCH_EMPTY_FOOTER_ROW} img[alt='empty table']")  # empty table 일러스트(visible 여부 확인용)
    SEARCH_EMPTY_TITLE = (By.CSS_SELECTOR, f"{SEARCH_EMPTY_FOOTER_ROW} h6.MuiTypography-subtitle2")  # '검색 결과가 없습니다.' 타이틀 — SEARCH_NO_RESULT_TEXT와 일치 확인용
    SEARCH_EMPTY_HINT = (By.CSS_SELECTOR, f"{SEARCH_EMPTY_FOOTER_ROW} p.MuiTypography-body2")  # '입력한 검색어를 다시 확인해주세요.' 안내 — SEARCH_NO_RESULT_HINT와 일치 확인용
    STUDENT_DATA_ROW = "tr.MuiTableRow-root:not(.MuiTableRow-footer)"

    # TD-011: 학생 추가 버튼
    ADD_STUDENT_BUTTON = (By.CSS_SELECTOR, "button:has(svg[data-testid='plusIcon'])")

    # TD-012: 학생 정보 엑셀 업로드
    EXCEL_UPLOAD_FILE_INPUT = (
        By.CSS_SELECTOR,
        "div[role='dialog'] input[type='file'][accept*='xlsx']",
    )

    # TD-013: 생성 결과 받기 (다국어 대비 — 텍스트 대신 CSS/구조로 탐색)
    DOWNLOAD_RESULT_BUTTON = (
        By.CSS_SELECTOR,
        "button.MuiLoadingButton-root.MuiButton-containedSecondary[type='button']",
    )

    # TD-015: 학생 선택 삭제
    STUDENT_ROW_CHECKBOX = "td:nth-child(1) input[type='checkbox']"
    DELETE_CONFIRM_BUTTON = (
        By.CSS_SELECTOR,
        "div[role='dialog'] button.MuiButton-containedError[type='button']",
    )
    CANCEL_SELECTION_BUTTON = (
        By.CSS_SELECTOR,
        "button.MuiButton-text.MuiButton-textSecondary[type='button']",
    )

    def __init__(self, driver, base_url):
        super().__init__(driver)
        self.base_url = base_url

    def dismiss_help_tooltip_if_visible(self):
        """ToolPage에 위임 — 도구 화면 토큰 안내 tooltip 닫기"""
        return ToolPage(self.driver, self.base_url).dismiss_help_tooltip_if_visible()

    @property
    def tools_list_url(self):
        """도구 목록 페이지 기대 URL (base_url에 /ai-helpy-chat 포함 여부 무관)"""
        base = self.base_url.rstrip("/")
        if base.endswith("/ai-helpy-chat"):
            return f"{base}/tools"
        return f"{base}{self.TOOLS_LIST_PATH}"

    # =========================================================================
    # TD-001: 돌아가기 테스트용
    # =========================================================================

    def _url_path_without_hash(self, url=None):
        """URL에서 #student-info 등 hash fragment 제거"""
        return (url or self.driver.current_url).split("#")[0].rstrip("/")

    def is_tools_list_url(self, url=None):
        """도구 목록 URL인지 확인 (/ai-helpy-chat/tools, uuid 없음)"""
        return self._url_path_without_hash(url) == self.tools_list_url.rstrip("/")

    def is_detail_page_url(self, url=None):
        """세부 도구 페이지 URL인지 확인 (/ai-helpy-chat/tools/{uuid})"""
        current = self._url_path_without_hash(url)
        tools_root = self.tools_list_url.rstrip("/")
        return current.startswith(f"{tools_root}/") and current != tools_root

    def _find_tools_list_link(self):
        """화면에 보이는 [도구 목록] 브레드크럼 링크 반환 (동일 href 중복 대비)"""
        for locator in (self.TOOLS_LIST_LINK, self.TOOLS_LIST_LINK_FALLBACK):
            for link in self.driver.find_elements(*locator):
                if link.is_displayed() and link.is_enabled():
                    return link
        return None

    def wait_for_page_loaded(self):
        """
        세부 특기사항 페이지 로드 대기.

        temp 환경은 진입 시 #student-info 로 열려 form#student_evaluation 이
        바로 보이지 않을 수 있음 → uuid URL + 상단 탭 + [도구 목록] 링크로 확인.
        """
        WebDriverWait(self.driver, 20).until(
            lambda _driver: self.is_detail_page_url()
        )
        self.wait.until(EC.visibility_of_element_located(self.TAB))
        self.wait.until(lambda _driver: self._find_tools_list_link() is not None)
        self.dismiss_help_tooltip_if_visible()

    def click_tools_list_link(self):
        """[도구 목록] 클릭 → 도구 목록 페이지로 이동"""
        link = WebDriverWait(self.driver, 20).until(
            lambda _driver: self._find_tools_list_link()
        )
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});", link
        )
        try:
            link.click()
        except Exception:
            self.driver.execute_script("arguments[0].click();", link)

    def wait_for_tools_list_page(self):
        """도구 목록 URL + '도구 목록' 화면까지 대기 후 현재 URL 반환"""
        self.wait.until(lambda _driver: self.is_tools_list_url())
        tool_page = ToolPage(self.driver, self.base_url)
        if not tool_page.is_tools_page_loaded():
            raise TimeoutException(
                f"도구 목록 URL 도달 후 화면 로드 실패. URL: {self.driver.current_url}"
            )
        return self.driver.current_url

    # =========================================================================
    # TD-002: 수업 정보 입력
    # =========================================================================

    def _find_tab_by_name(self, tab_name):
        """상단 탭 element를 반환 해줌(수업 정보 입력 / 학생 정보 입력 및 생성)"""
        tabs = self.wait.until(EC.presence_of_all_elements_located(self.TAB))
        for tab in tabs:
            if tab.text.strip() == tab_name:
                return tab
        raise RuntimeError(f"탭 '{tab_name}'을 찾지 못했습니다.")

    def is_tab_selected(self, tab_name):
        """해당 탭이 현재 선택 상태인지 반환(선택되었으면 True)"""
        tab = self._find_tab_by_name(tab_name)
        return tab.get_attribute("aria-selected") == "true"

    def click_tab(self, tab_name):
        """탭 이름으로 탭 클릭"""
        tab = self._find_tab_by_name(tab_name)
        self.wait.until(EC.element_to_be_clickable(tab))
        tab.click()

    def ensure_class_info_tab(self):
        """
        수업 정보 입력 탭, 폼이 준비된 상태로 맞춘다 (클릭은 필요할 때만)

        open_class_info_tab_for_edit()와의 차이:
          - ensure: 이미 [수업 정보 입력] 탭이면 탭을 다시 클릭하지 않음
          - open:   현재 탭과 무관하게 항상 [수업 정보 입력] 탭을 클릭

        학생 정보 탭에 머물러 있을 때만 수업 정보 탭으로 전환한다.
        페이지 진입 직후·픽스처 setup처럼 '어느 탭에서 시작할지 모를 때' 사용.
        """
        if self.is_tab_selected(self.STUDENT_INFO_TAB_NAME):
            self.click_tab(self.CLASS_INFO_TAB_NAME)
            self.wait.until(lambda d: self.is_tab_selected(self.CLASS_INFO_TAB_NAME))
        self.wait.until(EC.visibility_of_element_located(self.FORM))

    def _find_enabled_reset_button(self):
        """[입력 내역 초기화] 버튼 중 클릭 가능한 것 반환 (없으면 None)"""
        # teardown 도중 버튼이 비활성화되어 초기화 불가능한 경우를 위해 생성
        for btn in self.driver.find_elements(
            self.RESET_INPUT_HISTORY_BUTTON[0],
            self.RESET_INPUT_HISTORY_BUTTON[1],
        ):
            if not btn.is_displayed():
                continue
            class_attr = btn.get_attribute("class") or ""
            if "Mui-disabled" in class_attr:
                continue
            if btn.get_attribute("disabled") not in (None, "", "false"):
                continue
            if btn.is_enabled():
                return btn
        return None

    def reset_input_history_if_available(self):
        """
        [입력 내역 초기화] 버튼이 활성이면 클릭해 수업, 학생 데이터를 모두 삭제

        초기화 후 수업 정보 입력 탭으로 이동한다
        버튼이 없거나 disabled면 skip하고 False 반환
        """
        short_wait = WebDriverWait(self.driver, 5)
        try:
            btn = short_wait.until(lambda _d: self._find_enabled_reset_button())
        except TimeoutException:
            return False

        self.wait.until(EC.element_to_be_clickable(btn)).click()

        # 팝업 렌더 대기 — 클릭 직후 find_elements만 하면 TD-003 teardown처럼
        # 수업 정보 탭에서 reset 시 '초기화 하기' 버튼을 못 찾는 경우가 있음
        dialog = self.wait.until(EC.visibility_of_element_located(self.CONFIRM_DIALOG))
        confirm_clicked = False
        for confirm_btn in dialog.find_elements(By.CSS_SELECTOR, "button"):
            if (
                confirm_btn.text.strip() == self.RESET_CONFIRM_BUTTON_TEXT
                and confirm_btn.is_enabled()
            ):
                confirm_btn.click()
                confirm_clicked = True
                break
        if not confirm_clicked:
            raise RuntimeError(
                f"초기화 팝업에서 '{self.RESET_CONFIRM_BUTTON_TEXT}' 버튼을 찾지 못했습니다."
            )
        self.wait.until(EC.invisibility_of_element_located(self.CONFIRM_DIALOG))
        # 학생 정보 탭에서 초기화하면 폼이 바로 안 보일 수 있음 → 수업 정보 탭 전환 후 대기
        self.ensure_class_info_tab()
        return True

    def is_student_info_tab_accessible(self):
        """학생 정보 탭이 선택 가능한 상태인지 (수업 정보 저장 완료 후)"""
        try:
            tab = self._find_tab_by_name(self.STUDENT_INFO_TAB_NAME)
        except RuntimeError:
            return False
        if tab.get_attribute("aria-disabled") == "true":
            return False
        class_attr = tab.get_attribute("class") or ""
        return "Mui-disabled" not in class_attr

    def is_class_info_displayed_as(self, case):
        """학생 정보 탭 상단 표시값이 case와 일치하는지"""
        if not self.is_student_info_tab_accessible():
            return False
        if not self.is_tab_selected(self.STUDENT_INFO_TAB_NAME):
            self.click_tab(self.STUDENT_INFO_TAB_NAME)
            self.wait.until(lambda d: self.is_tab_selected(self.STUDENT_INFO_TAB_NAME))
        displayed = self.get_displayed_class_info()
        return all(displayed.get(label) == case[label] for label in case)

    def setup_class_info_and_go_to_student_tab(self, school_level, grade, subject, unit):
        """
        픽스처용: 수업 정보 저장 후 학생 정보 탭까지 이동.

        1. 입력 내역 초기화 가능 → 초기화 후 새로 입력
        2. 이미 동일 수업 정보 저장됨 → [다음으로] 생략, 학생 탭만 확인
        3. 그 외 → 수업 정보 입력 후 제출
        """
        case = {
            "학교급": school_level,
            "학년": grade,
            "과목": subject,
            "단원": unit,
        }
        if self.reset_input_history_if_available():
            self.fill_class_info(school_level, grade, subject, unit)
            self.submit_class_info_and_go_to_student_tab()
            return "reset"

        if self.is_class_info_displayed_as(case):
            self.ensure_student_info_tab()
            return "already_saved"

        self.ensure_class_info_tab()
        self.fill_class_info(school_level, grade, subject, unit)
        self.submit_class_info_and_go_to_student_tab()
        return "filled"

    def _select_mui_select(self, combobox_index, value):
        """학교급, 학년 드롭다운을 열고 value로 옵션을 고르는 공통 메서드"""
        comboboxes = self.wait.until(
            EC.presence_of_all_elements_located(self.SELECT_COMBOBOX)
        )
        comboboxes[combobox_index].click()

        # value 값과 일치하는 옵션을 찾아 클릭
        option_locator = (By.CSS_SELECTOR, self.LISTBOX_OPTION.format(value))
        option = self.wait.until(EC.element_to_be_clickable(option_locator))
        option.click()

    def select_school_level(self, level_name):
        """학교급 선택 (예: 초등학교)"""
        self._select_mui_select(0, level_name)

    def select_grade(self, grade_name):
        """학년 선택 (예: 1학년)"""
        self._select_mui_select(1, grade_name)

    def select_subject(self, subject_name):
        """과목에서 옵션 선택 (예: 국어)"""
        subject_input = self.wait.until(EC.element_to_be_clickable(self.SUBJECT_INPUT))
        subject_input.click()

        self.wait.until(
            lambda d: d.find_element(
                By.CSS_SELECTOR,
                "input[placeholder='과목을 선택해주세요. (직접 입력 가능)']",
            ).get_attribute("aria-expanded") == "true"
        )

        options = self.wait.until(
            EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, "ul[role='listbox'] li[role='option']")
            )
        )
        for option in options:
            if option.text.strip() == subject_name:
                option.click()
                return

        raise RuntimeError(f"과목 '{subject_name}'을 드롭다운에서 찾지 못했습니다.")

    def enter_unit(self, unit_text):
        """수업 단원 입력 (기존 값 지우고 새로 입력)"""
        unit_input = self.wait.until(EC.element_to_be_clickable(self.UNIT_INPUT))
        unit_input.click()
        unit_input.send_keys(Keys.CONTROL, "a")
        unit_input.send_keys(Keys.BACKSPACE)
        unit_input.send_keys(unit_text)

    def fill_class_info(self, school_level, grade, subject, unit):
        """수업 정보 입력 (학교급·학년·과목·단원)"""
        self.select_school_level(school_level)
        self.select_grade(grade)
        self.select_subject(subject)
        self.enter_unit(unit)

    def get_class_info_form_values(self):
        """수업 정보 입력 폼 현재 값 반환"""
        self.wait.until(EC.visibility_of_element_located(self.FORM))
        comboboxes = self.driver.find_elements(*self.SELECT_COMBOBOX)
        school = comboboxes[0].text.strip() if len(comboboxes) > 0 else ""
        grade = comboboxes[1].text.strip() if len(comboboxes) > 1 else ""
        subject = (
            self.driver.find_element(*self.SUBJECT_INPUT).get_attribute("value") or ""
        ).strip()
        unit = (
            self.driver.find_element(*self.UNIT_INPUT).get_attribute("value") or ""
        ).strip()
        return {
            "학교급": school,
            "학년": grade,
            "과목": subject,
            "단원": unit,
        }

    def is_class_info_form_empty(self):
        """수업 정보 4칸이 모두 미선택/공란 상태인지"""
        values = self.get_class_info_form_values()
        return (
            values["학교급"] == self.CLASS_INFO_SCHOOL_PLACEHOLDER
            and values["학년"] == self.CLASS_INFO_GRADE_PLACEHOLDER
            and not values["과목"]
            and not values["단원"]
        )

    def is_initial_student_table_state(self):
        """학생 0명 + placeholder 입력 행 1개인 초기 상태인지"""
        if self.get_student_count() != 0:
            return False
        if self.count_student_rows(saved_only=True) != 0:
            return False
        row = self.try_find_editable_student_row()
        if row is None:
            return False
        name = row.find_element(
            By.CSS_SELECTOR, "td:nth-child(2) p[role='button']"
        ).text.strip()
        return name == self.STUDENT_NAME_PLACEHOLDER

    def open_class_info_tab_for_edit(self):
        """
        [수업 정보 입력] 탭을 항상 클릭한 뒤 폼 로드까지 대기

        ensure_class_info_tab()와의 차이:
          - ensure: 이미 수업 정보 탭이면 클릭 생략
          - open:   학생 정보 탭에서 돌아오거나 2,3회차 수정처럼
                    '탭 전환 동작 자체'를 검증/수행할 때 사용 (TD-002, TD-003, TD-007)
        """
        self.click_tab(self.CLASS_INFO_TAB_NAME)
        self.wait.until(lambda d: self.is_tab_selected(self.CLASS_INFO_TAB_NAME))
        self.wait.until(EC.visibility_of_element_located(self.FORM))

    def submit_class_info_and_go_to_student_tab(self):
        """
        [다음으로] 클릭 후 학생 정보 탭까지 이동

        최초 입력: 팝업 없이 바로 학생 정보 탭으로 이동
        기존 정보 수정: [수정하기] 팝업 클릭 후 학생 정보 탭으로 이동

        반환: True=팝업 [수정하기] 클릭함, False=팝업 없이 바로 이동
        """
        # 1. [다음으로] 클릭 — 수업 정보 제출
        self.click(self.NEXT_BUTTON)

        # 2. 확인 팝업 분기 (최초 입력 or 기존 정보 수정)
        #    - 팝업 있음 → [수정하기] 클릭
        #    - 팝업 없음 → 3초 대기 후 그대로 진행 (최초 입력)
        modify_clicked = False # 팝업 [수정하기] 클릭 여부 확인용
        short_wait = WebDriverWait(self.driver, 3)
        try:
            dialog = short_wait.until(EC.visibility_of_element_located(self.CONFIRM_DIALOG))
        except TimeoutException:
            pass
        else:
            for button in dialog.find_elements(By.CSS_SELECTOR, "button.MuiButton-containedSecondary"):
                if button.text.strip() == self.MODIFY_BUTTON_TEXT:
                    button.click()
                    short_wait.until(EC.invisibility_of_element_located(self.CONFIRM_DIALOG))
                    modify_clicked = True
                    break
            else:
                raise RuntimeError("확인 팝업에서 [수정하기] 버튼을 찾지 못했습니다.")

        # 3. 학생 정보 입력 및 생성 탭으로 이동했는지 대기
        self.wait.until(lambda d: self.is_tab_selected(self.STUDENT_INFO_TAB_NAME))
        self.dismiss_help_tooltip_if_visible()

        return modify_clicked

    def get_displayed_class_info(self):
        """학생 정보 탭 상단에 표시된 수업 정보 반환"""
        self.wait.until(lambda d: self.is_tab_selected(self.STUDENT_INFO_TAB_NAME))
        info = {}

        for stack in self.driver.find_elements(By.CSS_SELECTOR, "div.MuiStack-root"):
            labels = stack.find_elements(By.CSS_SELECTOR, "p.MuiTypography-body2")
            values = stack.find_elements(By.CSS_SELECTOR, "h6.MuiTypography-subtitle2")
            if len(labels) != 1 or len(values) != 1:
                continue

            label = labels[0].text.strip()
            if label in self.CLASS_INFO_LABELS:
                info[label] = values[0].text.strip()

        return info

    # =========================================================================
    # TD-003~007
    # =========================================================================

    def click_edit_class_info_button(self):
        """학생 정보 탭 수업 정보 영역 편집 아이콘 클릭"""
        self.wait.until(EC.element_to_be_clickable(self.EDIT_CLASS_INFO_BUTTON)).click()

    def wait_for_class_info_tab_and_form(self):
        """편집 아이콘 등으로 탭 이동 후 수업 정보 폼 로드 완료 대기
        - TD-003에서 잘 이동했는지 확인하기 위함
        """
        self.wait.until(lambda d: self.is_tab_selected(self.CLASS_INFO_TAB_NAME))
        self.wait.until(EC.visibility_of_element_located(self.FORM))

    def ensure_student_info_tab(self):
        """
        학생 정보 탭이 선택된 상태로 맞춘다 (클릭은 필요할 때만)

        go_to_student_info_tab()와의 차이:
          - ensure: 이미 [학생 정보 입력 및 생성] 탭이면 탭을 다시 클릭하지 않음
          - go_to:  현재 탭과 무관하게 항상 학생 정보 탭을 클릭

        픽스처 -> 학생 입력 전처럼 '이미 학생 탭이면 그대로' 진행할 때 사용
        """
        if not self.is_tab_selected(self.STUDENT_INFO_TAB_NAME):
            self.click_tab(self.STUDENT_INFO_TAB_NAME)
            self.wait.until(lambda d: self.is_tab_selected(self.STUDENT_INFO_TAB_NAME))
        self.dismiss_help_tooltip_if_visible()

    def go_to_student_info_tab(self):
        """
        [학생 정보 입력 및 생성] 탭을 항상 클릭한 뒤 선택 완료까지 대기한다

        ensure_student_info_tab()와의 차이:
          - ensure: 이미 학생 정보 탭이면 클릭 생략
          - go_to:  수업 정보 편집 후 '탭으로 복귀'처럼
                    탭 클릭·전환 동작이 필요할 때 사용 (TD-003)
        """
        self.click_tab(self.STUDENT_INFO_TAB_NAME)
        self.wait.until(lambda d: self.is_tab_selected(self.STUDENT_INFO_TAB_NAME))

    def click_additional_request_field(self):
        """요청사항 필드 클릭 → 편집 모드 진입"""
        self.wait.until(EC.element_to_be_clickable(self.ADDITIONAL_REQUEST_FIELD)).click()

    def type_in_request_field(self, text):
        """요청사항 textarea에 텍스트 입력 (maxlength=200 필드만 대상)"""
        textarea = self.wait.until(EC.element_to_be_clickable(self.ADDITIONAL_REQUEST_TEXTAREA))
        textarea.click()
        textarea.send_keys(text)

    def get_request_char_counter(self):
        """요청사항 글자수 카운터 텍스트 반환 (예: 200/200)"""
        counter = self.wait.until(EC.visibility_of_element_located(self.REQUEST_CHAR_COUNTER))
        return counter.text.strip()

    def _get_request_action_button(self, button_text):
        """요청사항 영역의 저장/취소 버튼 반환"""
        self.wait.until(EC.presence_of_element_located(self.REQUEST_BUTTON))
        for btn in self.driver.find_elements(
            By.CSS_SELECTOR,
            "td:has(textarea[maxlength='200']) button.MuiButton-sizeSmall",
        ):
            if btn.text.strip() == button_text:
                return btn
        raise RuntimeError(f"요청사항 '{button_text}' 버튼을 찾지 못했습니다.")

    def wait_for_request_field_closed(self):
        """요청사항 편집 모드 종료 대기 (저장/취소 후 p 태그 복귀)"""
        self.wait.until(EC.visibility_of_element_located(self.ADDITIONAL_REQUEST_FIELD))

    def cancel_additional_request_edit(self):
        """요청사항 편집 취소 → 초기 표시 상태 복귀"""
        self._get_request_action_button(self.CANCEL_BUTTON_TEXT).click()
        self.wait_for_request_field_closed()

    # =========================================================================
    # TD-004~006: 학생 정보 입력
    # =========================================================================

    def _iter_student_table_rows(self):
        """footer 제외, 이름 셀이 있는 학생 테이블 행 (row, 이름 텍스트)"""
        for row in self.driver.find_elements(By.CSS_SELECTOR, self.STUDENT_DATA_ROW):
            if not row.is_displayed():
                continue
            name_fields = row.find_elements(
                By.CSS_SELECTOR, "td:nth-child(2) p[role='button']"
            )
            if not name_fields:
                continue
            yield row, name_fields[0].text.strip()

    def count_student_rows(self, saved_only=False):
        """
        학생 테이블 행 수.

        saved_only=False: placeholder 입력 행 포함 (TD-011 등)
        saved_only=True:  저장된 학생만 (검색·삭제 검증 등)
        """
        count = 0
        for _row, name_text in self._iter_student_table_rows():
            if saved_only and name_text in (self.STUDENT_NAME_PLACEHOLDER, "-", ""):
                continue
            count += 1
        return count

    def get_displayed_student_row_count(self):
        """현재 화면에 표시된 저장된 학생 데이터 행 수"""
        return self.count_student_rows(saved_only=True)

    def _find_editable_student_row(self):
        """입력 대기 중인 학생 행(이름 placeholder) 반환"""
        for row in self.driver.find_elements(By.CSS_SELECTOR, "tr.MuiTableRow-root"):
            name_fields = row.find_elements(
                By.CSS_SELECTOR, "td:nth-child(2) p[role='button']"
            )
            if not name_fields:
                continue
            if name_fields[0].text.strip() == self.STUDENT_NAME_PLACEHOLDER:
                return row
        raise RuntimeError(f"입력 가능한 학생 행('{self.STUDENT_NAME_PLACEHOLDER}')을 찾지 못했습니다.")

    def try_find_editable_student_row(self):
        """입력 대기 placeholder 행 (없으면 None)"""
        try:
            return self._find_editable_student_row()
        except RuntimeError:
            return None

    def fill_student_name_and_save(self, name, row=None):
        """입력 행에 학생 이름 입력 후 저장 (row 미지정 시 현재 입력 행)"""
        row = row or self._find_editable_student_row()
        self.dismiss_help_tooltip_if_visible()
        name_field = row.find_element(By.CSS_SELECTOR, "td:nth-child(2) p[role='button']")
        self.wait.until(EC.element_to_be_clickable(name_field)).click()
        self.driver.switch_to.active_element.send_keys(name)
        row.find_element(
            By.CSS_SELECTOR, "td:nth-child(2) button.MuiButton-sizeSmall"
        ).click()
        return row

    def _click_keyword_dialog_button(self, button_text):
        """키워드 팝업(dialog) 안에서 버튼 텍스트로 클릭"""
        self.wait.until(
            lambda _driver: any(
                btn.text.strip() == button_text and btn.is_enabled()
                for btn in _driver.find_elements(
                    By.CSS_SELECTOR, "div[role='dialog'] button"
                )
            )
        )
        for btn in self.driver.find_elements(By.CSS_SELECTOR, "div[role='dialog'] button"):
            if btn.text.strip() == button_text and btn.is_enabled():
                btn.click()
                return
        raise RuntimeError(f"키워드 팝업에서 '{button_text}' 버튼을 찾지 못했습니다.")

    def fill_keyword_and_save(self, keyword, row=None):
        """입력 행에서 활동 키워드 팝업 → 직접 입력 → 추가 → 저장"""
        row = row or self._find_editable_student_row()
        row.find_element(By.CSS_SELECTOR, "td:nth-child(3) button").click()
        input_el = self.wait.until(EC.element_to_be_clickable(self.KEYWORD_DIALOG_INPUT))
        input_el.send_keys(keyword)
        self._click_keyword_dialog_button(self.ADD_BUTTON_TEXT)
        save_btn = self.wait.until(EC.element_to_be_clickable(self.KEYWORD_DIALOG_SAVE))
        save_btn.click()
        self.wait.until(EC.invisibility_of_element_located(self.CONFIRM_DIALOG))
        self._wait_for_keyword_chip(keyword)
        return self.find_student_row_by_keyword(keyword)

    def _wait_for_keyword_chip(self, keyword=None):
        """키워드 칩 표시 대기 (keyword 지정 시 해당 텍스트 칩)"""
        def _chip_with_text(_driver):
            for chip in _driver.find_elements(*self.KEYWORD_CHIP_LABEL):
                text = chip.text.strip()
                if not text or not chip.is_displayed():
                    continue
                if keyword is None or text == keyword:
                    return chip
            return False

        WebDriverWait(self.driver, 15).until(_chip_with_text)

    def find_student_row_by_keyword(self, keyword):
        """
        저장된 활동 키워드(3열 칩)로 학생 행 찾기.

        동일 키워드가 여러 명이면 테이블 상단부터 첫 매칭 행을 반환.
        """
        for row in self.driver.find_elements(By.CSS_SELECTOR, self.STUDENT_DATA_ROW):
            for chip in row.find_elements(
                By.CSS_SELECTOR, "td:nth-child(3) .MuiChip-root span.MuiChip-label"
            ):
                if chip.text.strip() == keyword:
                    return row
        raise RuntimeError(f"키워드 '{keyword}'가 있는 학생 행을 찾지 못했습니다.")

    def get_student_row_display(self, row, fields=("name", "keyword", "request"), include_ai=False):
        """
        학생 행 표시값. fields로 필요한 항목만 조회.

        AI 생성 전에는 include_ai=False (기본) — TD-004·012에서 단계별 검증용.
        """
        display = {}
        if "name" in fields:
            display["name"] = row.find_element(
                By.CSS_SELECTOR, "td:nth-child(2) p[role='button']"
            ).text.strip()
        if "keyword" in fields:
            display["keyword"] = row.find_element(
                By.CSS_SELECTOR, "td:nth-child(3) .MuiChip-root span.MuiChip-label"
            ).text.strip()
        if "request" in fields:
            display["request"] = row.find_element(
                By.CSS_SELECTOR, "td:nth-child(4) p[role='button']"
            ).text.strip()
        if include_ai:
            ai_field = row.find_element(
                By.CSS_SELECTOR, "td:nth-child(5) p[role='button']"
            )
            display["ai_result"] = (
                ai_field.get_attribute("textContent") or ai_field.text or ""
            ).strip()
        return display

    def _request_textarea_in_row(self, row):
        """행 내 표시 중인 요청사항 textarea (없으면 False)"""
        for textarea in row.find_elements(By.CSS_SELECTOR, "textarea[maxlength='200']"):
            if textarea.is_displayed() and textarea.is_enabled():
                return textarea
        return False

    def save_additional_request(self, text, row=None, keyword=None):
        """학생 행에 요청사항 입력 후 저장 (저장 시 AI 생성 자동 시작)"""
        if row is None:
            row = (
                self.find_student_row_by_keyword(keyword)
                if keyword
                else self._find_editable_student_row()
            )
        lookup_keyword = keyword
        if not lookup_keyword:
            chips = row.find_elements(
                By.CSS_SELECTOR, "td:nth-child(3) .MuiChip-root span.MuiChip-label"
            )
            if chips:
                lookup_keyword = chips[0].text.strip()
        request_field = row.find_element(
            By.CSS_SELECTOR, "td:nth-child(4) p[role='button']"
        )
        self.wait.until(EC.element_to_be_clickable(request_field)).click()
        textarea = WebDriverWait(self.driver, 10).until(
            lambda _d: self._request_textarea_in_row(row)
        )
        textarea.click()
        textarea.send_keys(text)
        for btn in row.find_elements(
            By.CSS_SELECTOR, "td:nth-child(4) button.MuiButton-sizeSmall"
        ):
            if btn.text.strip() == self.SAVE_BUTTON_TEXT:
                btn.click()
                if lookup_keyword:
                    return self.find_student_row_by_keyword(lookup_keyword)
                return row
        raise RuntimeError(f"요청사항 '{self.SAVE_BUTTON_TEXT}' 버튼을 찾지 못했습니다.")

    def add_student_with_details(self, name, keyword, request):
        """
        학생 1명 추가: 이름·키워드·요청사항 입력.

        AI 스피너는 백그라운드로 돌아도 다음 [+ 학생 추가] 가능 (TD-008~011 setup 등).
        AI 결과 검증은 TD-004처럼 별도 wait 호출.
        """
        row = self._find_editable_student_row()
        self.fill_student_name_and_save(name, row=row)
        self.fill_keyword_and_save(keyword, row=row)
        row = self.find_student_row_by_keyword(keyword)
        self.save_additional_request(request, row=row)
        return row

    def wait_for_ai_generation_complete(self, timeout=30, row=None):
        """AI 생성 완료 대기 — 스피너 종료 + AI 결과 텍스트 표시

        row를 넘기면 해당 학생 행만 검사 (TD-004 등). 생략 시 표에 보이는
        모든 스피너가 사라질 때까지 대기 (TD-012 등).
        """
        spinner_css = "td:nth-child(5) span.MuiCircularProgress-root"
        table_spinner_css = (
            "tr.MuiTableRow-root td:nth-child(5) span.MuiCircularProgress-root"
        )

        def _ai_ready(_driver):
            if row is not None:
                for spinner in row.find_elements(By.CSS_SELECTOR, spinner_css):
                    if spinner.is_displayed():
                        return False
                ai_fields = row.find_elements(
                    By.CSS_SELECTOR, "td:nth-child(5) p[role='button']"
                )
                if not ai_fields:
                    return False
                ai_text = (ai_fields[0].get_attribute("textContent") or "").strip()
                return bool(ai_text and ai_text != "-")

            for spinner in _driver.find_elements(By.CSS_SELECTOR, table_spinner_css):
                if spinner.is_displayed():
                    return False
            return True

        if row is not None:
            try:
                WebDriverWait(self.driver, 5).until(
                    lambda _d: any(
                        s.is_displayed()
                        for s in row.find_elements(By.CSS_SELECTOR, spinner_css)
                    )
                )
            except TimeoutException:
                pass

        WebDriverWait(self.driver, timeout).until(_ai_ready)

    def wait_for_all_ai_generation_complete(self, expected_count, timeout=60):
        """모든 학생 행의 AI 스피너 종료 + AI 결과 텍스트 표시까지 대기"""
        spinner_css = (
            "tr.MuiTableRow-root td:nth-child(5) span.MuiCircularProgress-root"
        )

        def _all_ai_ready(_driver):
            for spinner in _driver.find_elements(By.CSS_SELECTOR, spinner_css):
                if spinner.is_displayed():
                    return False

            ready = 0
            for row in _driver.find_elements(By.CSS_SELECTOR, self.STUDENT_DATA_ROW):
                if not row.is_displayed():
                    continue
                name_fields = row.find_elements(
                    By.CSS_SELECTOR, "td:nth-child(2) p[role='button']"
                )
                if not name_fields:
                    continue
                name_text = name_fields[0].text.strip()
                if name_text in (self.STUDENT_NAME_PLACEHOLDER, "-", ""):
                    continue
                ai_fields = row.find_elements(
                    By.CSS_SELECTOR, "td:nth-child(5) p[role='button']"
                )
                if not ai_fields:
                    continue
                ai_text = (ai_fields[0].get_attribute("textContent") or "").strip()
                if ai_text and ai_text != "-":
                    ready += 1
            return ready >= expected_count

        WebDriverWait(self.driver, timeout).until(_all_ai_ready)

    def get_ai_result_by_keyword(self, keyword):
        """키워드로 학생 행을 찾아 AI 생성 결과 전체 텍스트 반환"""
        row = self.find_student_row_by_keyword(keyword)
        ai_field = row.find_element(
            By.CSS_SELECTOR, "td:nth-child(5) p[role='button']"
        )
        return (ai_field.get_attribute("textContent") or ai_field.text or "").strip()

    def snapshot_stable_ai_results_by_keywords(
        self, keywords, stable_seconds=2, timeout=60
    ):
        """
        모든 키워드 행의 AI 텍스트가 stable_seconds 동안 변하지 않을 때까지 대기 후
        {키워드: AI 텍스트} 스냅샷 반환 (다운로드 직전 캡처용)
        """
        deadline = time.time() + timeout
        last_snapshot = None
        stable_since = None

        while time.time() < deadline:
            snapshot = {}
            for keyword in keywords:
                text = self.get_ai_result_by_keyword(keyword)
                if not text or text == "-":
                    snapshot = None
                    break
                snapshot[keyword] = text

            if snapshot is None:
                last_snapshot = None
                stable_since = None
                time.sleep(0.3)
                continue

            if snapshot == last_snapshot:
                if stable_since and time.time() - stable_since >= stable_seconds:
                    return snapshot
            else:
                last_snapshot = snapshot
                stable_since = time.time()
            time.sleep(0.3)

        raise TimeoutException(
            f"AI 텍스트가 {stable_seconds}초간 안정되지 않았습니다: {keywords}"
        )

    # =========================================================================
    # TD-008~010: 학생 검색
    # =========================================================================

    def get_student_count(self):
        """검색창 우측 '총 n명' 텍스트를 읽어 int로 반환"""
        count_text = self.wait.until(EC.visibility_of_element_located(self.STUDENT_COUNT_TEXT)).text.strip()
        match = re.search(r"총\s*(\d+)\s*명", count_text)
        if not match:
            raise ValueError(f"'총 n명' 형식이 아닙니다: {count_text!r}")
        return int(match.group(1))

    def search_student_by_name(self, query, expected_count=None, timeout=5):
        """학생 이름 검색 (입력 즉시 필터, expected_count까지 반영 대기)"""
        search_input = self.wait.until(EC.element_to_be_clickable(self.STUDENT_SEARCH_INPUT))
        total_before = self.get_student_count()
        search_input.click()
        search_input.send_keys(Keys.CONTROL, "a")
        search_input.send_keys(Keys.BACKSPACE)
        if query:
            search_input.send_keys(query)

        def _search_applied(_driver):
            count = self.get_student_count()
            row_count = self.get_displayed_student_row_count()
            if count != row_count:
                return False
            if expected_count is not None:
                return count == expected_count
            if not query:
                return count == total_before
            return count < total_before or count == 0

        WebDriverWait(self.driver, timeout).until(_search_applied)

    def is_search_empty_state_displayed(self):
        """검색 결과 없음 empty state(이미지·안내 문구) 표시 여부 — TD-010"""
        def _empty_state_ready(_driver):
            images = self.driver.find_elements(*self.SEARCH_EMPTY_IMAGE)
            if not images or not images[0].is_displayed():
                return False
            titles = self.driver.find_elements(*self.SEARCH_EMPTY_TITLE)
            hints = self.driver.find_elements(*self.SEARCH_EMPTY_HINT)
            if not titles or not hints:
                return False
            title, hint = titles[0], hints[0]
            return (
                title.is_displayed()
                and hint.is_displayed()
                and title.text.strip() == self.SEARCH_NO_RESULT_TEXT
                and hint.text.strip() == self.SEARCH_NO_RESULT_HINT
            )

        try:
            WebDriverWait(self.driver, 10).until(_empty_state_ready)
            return True
        except TimeoutException:
            return False

    # =========================================================================
    # TD-011: 학생 추가 버튼
    # =========================================================================

    def get_last_student_table_row(self):
        """학생 테이블 마지막 데이터 행"""
        rows = [row for row, _ in self._iter_student_table_rows()]
        if not rows:
            raise RuntimeError("학생 테이블 행을 찾지 못했습니다")
        return rows[-1]

    def click_add_student_button(self):
        """[+ 학생 추가] 클릭 후 새 입력 행 표시 대기"""
        before = self.count_student_rows()
        editable_before = self.try_find_editable_student_row()
        btn = self.wait.until(EC.element_to_be_clickable(self.ADD_STUDENT_BUTTON))
        self.dismiss_help_tooltip_if_visible()
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
        btn.click()

        def _row_added(_driver):
            if self.count_student_rows() > before:
                return True
            if editable_before is None and self.try_find_editable_student_row() is not None:
                return True
            return False

        WebDriverWait(self.driver, 15).until(_row_added)

    def verify_added_student_row_editable(self, row, probe_text="T"):
        """
        TD-011: 추가된 학생 행에서 이름 입력, 키워드 팝업, 요청사항 textarea 동작 확인
        """
        name_field = row.find_element(By.CSS_SELECTOR, "td:nth-child(2) p[role='button']")
        self.wait.until(EC.element_to_be_clickable(name_field)).click()
        active = self.driver.switch_to.active_element
        assert active.tag_name.lower() in ("input", "textarea"), (
            f"학생 이름 입력 element 아님: {active.tag_name}"
        )
        active.send_keys(probe_text)
        assert probe_text in (active.get_attribute("value") or ""), (
            "학생 이름 칸에 텍스트 입력되지 않음"
        )
        active.send_keys(Keys.ESCAPE)

        self.fill_keyword_and_save(probe_text, row=row)
        row = self.find_student_row_by_keyword(probe_text)

        request_field = row.find_element(By.CSS_SELECTOR, "td:nth-child(4) p[role='button']")
        self.wait.until(EC.element_to_be_clickable(request_field)).click()
        textarea = WebDriverWait(self.driver, 10).until(
            lambda _driver: self._request_textarea_in_row(row)
        )
        assert textarea.tag_name.lower() == "textarea", (
            f"추가 요청사항 입력 element 아님: {textarea.tag_name}"
        )
        textarea.send_keys(probe_text)
        assert probe_text in (textarea.get_attribute("value") or ""), (
            "추가 요청사항 칸에 텍스트 입력되지 않음"
        )
        textarea.send_keys(Keys.ESCAPE)

    # =========================================================================
    # TD-012: 학생 정보 엑셀 업로드
    # =========================================================================

    def upload_student_excel(self, file_path, expected_count):
        """
        [학생 정보 엑셀 업로드] → dialog file input에 경로 전달 → [저장]

        OS 파일 선택창 없이 send_keys(abs_path)로 업로드
        """
        self.dismiss_help_tooltip_if_visible()
        upload_btn = None
        for btn in self.driver.find_elements(
            By.CSS_SELECTOR, "button.MuiButton-outlinedSecondary"
        ):
            if "엑셀" in btn.text:
                upload_btn = btn
                break
        if upload_btn is None:
            raise RuntimeError("학생 정보 엑셀 업로드 버튼을 찾지 못했습니다.")

        self.wait.until(EC.element_to_be_clickable(upload_btn)).click()
        self.wait.until(EC.visibility_of_element_located(self.CONFIRM_DIALOG))
        file_input = self.wait.until(
            EC.presence_of_element_located(self.EXCEL_UPLOAD_FILE_INPUT)
        )
        file_input.send_keys(file_path)

        for btn in self.driver.find_elements(
            By.CSS_SELECTOR, "div[role='dialog'] button"
        ):
            if btn.text.strip() == self.SAVE_BUTTON_TEXT:
                btn.click()
                break
        else:
            raise RuntimeError(
                f"엑셀 업로드 팝업에서 '{self.SAVE_BUTTON_TEXT}' 버튼을 찾지 못했습니다."
            )

        self.wait.until(EC.invisibility_of_element_located(self.CONFIRM_DIALOG))
        WebDriverWait(self.driver, 15).until(
            lambda _driver: self.get_student_count() == expected_count
        )

    # =========================================================================
    # TD-013: 생성 결과 받기 (엑셀 다운로드)
    # =========================================================================

    def _find_download_result_button(self):
        """학생 정보 탭 [생성 결과 받기] — dialog 밖 containedSecondary LoadingButton"""
        for btn in self.driver.find_elements(*self.DOWNLOAD_RESULT_BUTTON):
            if not btn.is_displayed() or not btn.is_enabled():
                continue
            if btn.find_elements(By.XPATH, "./ancestor::div[@role='dialog']"):
                continue
            return btn
        return None

    def click_download_generation_result(self):
        """[생성 결과 받기] 클릭 — 클릭 후 브라우저 다운로드 폴더에 xlsx 생성"""
        self.dismiss_help_tooltip_if_visible()
        btn = WebDriverWait(self.driver, 15).until(
            lambda _driver: self._find_download_result_button()
        )
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});", btn
        )
        btn.click()

    def wait_for_download(self, download_dir, extension, before_files=None, timeout=60):
        """새 파일이 다운로드 완료될 때까지 대기 후 새로 생긴 파일 목록 반환"""
        before = set(before_files) if before_files else set()

        WebDriverWait(self.driver, timeout).until(
            lambda _driver: (
                len(set(glob.glob(os.path.join(download_dir, f"*.{extension}"))) - before)
                > 0
                and not glob.glob(os.path.join(download_dir, "*.crdownload"))
                and not glob.glob(os.path.join(download_dir, "*.tmp"))
            )
        )
        new_files = set(glob.glob(os.path.join(download_dir, f"*.{extension}"))) - before
        return list(new_files)

    # =========================================================================
    # TD-015: 학생 선택 삭제
    # =========================================================================

    def get_student_table_entries(self):
        """학생 데이터 행 목록 (표시 순서, 키워드·체크박스 포함)"""
        entries = []
        for row in self.driver.find_elements(By.CSS_SELECTOR, self.STUDENT_DATA_ROW):
            if not row.is_displayed():
                continue
            name_fields = row.find_elements(
                By.CSS_SELECTOR, "td:nth-child(2) p[role='button']"
            )
            if not name_fields:
                continue
            name_text = name_fields[0].text.strip()
            if name_text in (self.STUDENT_NAME_PLACEHOLDER, "-", ""):
                continue

            keyword = ""
            chips = row.find_elements(
                By.CSS_SELECTOR, "td:nth-child(3) .MuiChip-root span.MuiChip-label"
            )
            if chips:
                keyword = chips[0].text.strip()

            entries.append(
                {
                    "keyword": keyword,
                    "row": row,
                    "checkbox": row.find_element(
                        By.CSS_SELECTOR, self.STUDENT_ROW_CHECKBOX
                    ),
                }
            )
        return entries

    def select_student_rows_by_indices(self, indices):
        """학생 테이블 행 인덱스(0-based) 목록의 체크박스 선택"""
        entries = self.get_student_table_entries()
        for index in indices:
            if index < 0 or index >= len(entries):
                raise IndexError(f"학생 행 인덱스 범위 초과: {index}")
            checkbox = entries[index]["checkbox"]
            self.driver.execute_script("arguments[0].click();", checkbox)
            WebDriverWait(self.driver, 5).until(lambda _driver: checkbox.is_selected())

    def is_delete_selected_button_visible(self):
        """체크 선택 후 [N개 항목 삭제] 버튼 표시 여부"""
        return self._find_delete_selected_button() is not None

    def _find_delete_selected_button(self):
        """
        체크 선택 후 나타나는 [N개 항목 삭제] 버튼 (다국어 대비 — y좌표가 큰 enabled 버튼)
        """
        enabled = []
        for btn in self.driver.find_elements(*self.DOWNLOAD_RESULT_BUTTON):
            if not btn.is_displayed():
                continue
            if btn.find_elements(By.XPATH, "./ancestor::div[@role='dialog']"):
                continue
            if not btn.is_enabled() or "Mui-disabled" in (btn.get_attribute("class") or ""):
                continue
            enabled.append(btn)
        if not enabled:
            return None
        return max(enabled, key=lambda button: button.location["y"])

    def confirm_student_delete_dialog(self):
        """삭제 확인 팝업에서 [삭제하기] (containedError) 클릭"""
        dialog = self.wait.until(EC.visibility_of_element_located(self.CONFIRM_DIALOG))
        confirm_btn = dialog.find_element(*self.DELETE_CONFIRM_BUTTON)
        self.wait.until(EC.element_to_be_clickable(confirm_btn)).click()
        self.wait.until(EC.invisibility_of_element_located(self.CONFIRM_DIALOG))

    def delete_selected_students(self, expected_remaining_count, timeout=15):
        """선택된 학생 삭제 — 삭제 버튼 → 확인 팝업 → 인원 반영 대기"""
        self.dismiss_help_tooltip_if_visible()
        delete_btn = WebDriverWait(self.driver, 10).until(
            lambda _driver: self._find_delete_selected_button()
        )
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});", delete_btn
        )
        self.driver.execute_script("arguments[0].click();", delete_btn)
        self.confirm_student_delete_dialog()
        WebDriverWait(self.driver, timeout).until(
            lambda _driver: self.get_student_count() == expected_remaining_count
        )

    def is_student_present_by_keyword(self, keyword):
        """키워드로 학생 행 존재 여부"""
        try:
            self.find_student_row_by_keyword(keyword)
            return True
        except RuntimeError:
            return False

    # =========================================================================
    # TD-016: 학생 선택 취소
    # =========================================================================

    def _find_cancel_selection_button(self):
        """체크 선택 후 나타나는 [선택 취소] (textSecondary, 상단 초기화 버튼 제외)"""
        candidates = []
        for btn in self.driver.find_elements(*self.CANCEL_SELECTION_BUTTON):
            if not btn.is_displayed():
                continue
            if btn.find_elements(By.XPATH, "./ancestor::div[@role='dialog']"):
                continue
            if btn.find_elements(
                By.XPATH, ".//svg[@data-testid='rotate-rightIcon']"
            ):
                continue
            # 상단 [입력 내역 초기화] 등 학생 테이블 툴바 밖 버튼 제외
            if btn.location["y"] < 100:
                continue
            candidates.append(btn)
        if not candidates:
            return None
        delete_btn = self._find_delete_selected_button()
        if delete_btn is not None:
            delete_y = delete_btn.location["y"]
            return min(
                candidates,
                key=lambda button: abs(button.location["y"] - delete_y),
            )
        return max(candidates, key=lambda button: button.location["y"])

    def is_any_student_checkbox_selected(self):
        """학생 행 체크박스가 하나라도 선택됐는지"""
        return any(
            entry["checkbox"].is_selected()
            for entry in self.get_student_table_entries()
        )

    def are_all_student_checkboxes_unchecked(self):
        """모든 학생 행 체크박스 해제 여부"""
        entries = self.get_student_table_entries()
        if not entries:
            return False
        return all(not entry["checkbox"].is_selected() for entry in entries)

    def click_cancel_student_selection(self):
        """[선택 취소] 클릭 후 액션 버튼 영역 사라짐 대기"""
        self.dismiss_help_tooltip_if_visible()
        cancel_btn = WebDriverWait(self.driver, 10).until(
            lambda _driver: self._find_cancel_selection_button()
        )
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});", cancel_btn
        )
        self.driver.execute_script("arguments[0].click();", cancel_btn)
        WebDriverWait(self.driver, 10).until(
            lambda _driver: not self.is_any_student_checkbox_selected()
        )
