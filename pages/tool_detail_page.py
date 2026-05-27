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
"""

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from .base_page import BasePage


class ToolDetailPage(BasePage):
    """세부 특기사항 도구 페이지 조작 클래스"""

    TOOL_INDEX = 0  # 0번이 도구-세부 특기사항으로 가는 인덱스
    TOOLS_LIST_PATH = "/ai-helpy-chat/tools"    # 도구 목록 페이지 경로

    # TD-001: [도구 목록] 링크
    TOOLS_LIST_LINK = (By.CSS_SELECTOR, "a[href='/ai-helpy-chat/tools']")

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
    RESET_INPUT_HISTORY_BUTTON = (
        By.CSS_SELECTOR,
        "button:has(svg[data-testid='rotate-rightIcon'])",
    )  # 상단 고정 [입력 내역 초기화] 버튼
    RESET_CONFIRM_BUTTON_TEXT = "초기화 하기"  # 초기화 확인 팝업 버튼 텍스트

    # TD-003: 학생 정보 탭 수업 정보 편집 아이콘
    EDIT_CLASS_INFO_BUTTON = (By.CSS_SELECTOR, "button:has(svg[data-testid='pen-to-squareIcon'])")  # 수업 정보 편집(연필) 아이콘 버튼

    # TD-004~006: 학생 정보 입력 (이름, 키워드, 요청사항 등)
    # 요청사항 textarea만 maxlength=200 → 이름 필드와 구분
    ADDITIONAL_REQUEST_FIELD = (
        By.CSS_SELECTOR,
        "td:has(textarea[maxlength='200']) p[role='button']",  # 요청사항 공란 클릭 대상 (편집 모드 진입)
    )
    ADDITIONAL_REQUEST_TEXTAREA = (By.CSS_SELECTOR, "textarea[maxlength='200']")  # 요청사항 입력 textarea
    REQUEST_BUTTON = (
        By.CSS_SELECTOR,
        "td:has(textarea[maxlength='200']) button.MuiButton-sizeSmall",  # 요청사항 영역 저장/취소 버튼
    )
    REQUEST_CHAR_COUNTER = (
        By.CSS_SELECTOR,
        "td:has(textarea[maxlength='200']) span.MuiTypography-caption",  # 요청사항 글자수 카운터 (예: 200/200)
    )
    SAVE_BUTTON_TEXT = "저장"  # 저장 버튼 텍스트 (요청사항, 이름 등)
    CANCEL_BUTTON_TEXT = "취소"  # 취소 버튼 텍스트 (요청사항 편집)
    ADD_BUTTON_TEXT = "추가"  # 키워드 팝업 [추가] 버튼 텍스트

    # TD-004: 학생 정보 입력 해피케이스 (첫 번째 학생 행 기준)
    STUDENT_ROW = "tr.MuiTableRow-root:has(td:nth-child(2) p[role='button'])"  # 학생 데이터 행 CSS (이름 셀 있는 tr 가로선)
    STUDENT_NAME_CELL = f"{STUDENT_ROW} td:has(textarea:not([maxlength]))"  # 학생 이름 td (maxlength 있는 textarea로 안가게 하기 위해 세부지정)
    STUDENT_NAME_FIELD = (By.CSS_SELECTOR, f"{STUDENT_NAME_CELL} p[role='button']")  # 학생 이름 공란 클릭 대상
    STUDENT_NAME_SAVE_BUTTON = (By.CSS_SELECTOR, f"{STUDENT_NAME_CELL} button.MuiButton-sizeSmall")  # 학생 이름 저장 버튼
    KEYWORD_BUTTON = (By.CSS_SELECTOR, f"{STUDENT_ROW} td:nth-child(3) button")  # 활동 키워드 선택 버튼
    KEYWORD_CHIP_LABEL = (By.CSS_SELECTOR, "tr.MuiTableRow-root td:nth-child(3) .MuiChip-root span.MuiChip-label")  # 저장된 키워드 칩 텍스트
    KEYWORD_DIALOG_INPUT = (By.CSS_SELECTOR, "div[role='dialog'] input.MuiOutlinedInput-input[type='text']")  # 키워드 팝업 직접 입력란
    KEYWORD_DIALOG_SAVE = (By.CSS_SELECTOR, "div[role='dialog'] button[type='submit']")  # 키워드 팝업 [저장] 버튼
    REQUEST_DISPLAY = (By.CSS_SELECTOR, f"{STUDENT_ROW} td:has(textarea[maxlength='200']) p[role='button']")  # 저장된 요청사항 표시 p 태그
    AI_LOADING_SPINNER = (By.CSS_SELECTOR, f"{STUDENT_ROW} td:nth-child(5) span.MuiCircularProgress-root")  # AI 생성 중 로딩 스피너
    AI_RESULT_DISPLAY = (By.CSS_SELECTOR, f"{STUDENT_ROW} td:has(textarea[maxlength='500']) p[role='button']")  # AI 생성 결과 표시 p 태그

    # 향후 TD: 학생 선택 삭제(개별 체크박스 → 삭제) 시나리오용 locator·메서드 추가 예정

    def __init__(self, driver, base_url):
        super().__init__(driver)
        self.base_url = base_url

    @property
    def tools_list_url(self):
        """도구 목록 페이지 기대 URL"""
        # 실제 테스트 환경처럼 앞에 도메인이 바뀌어도 뒤에 경로만 맞으면 접근 가능하도록 설정
        return f"{self.base_url}{self.TOOLS_LIST_PATH}"

    # =========================================================================
    # TD-001: 돌아가기 테스트용
    # =========================================================================

    def wait_for_page_loaded(self):
        """세부 특기사항 페이지 로드 대기 (화면에 [도구 목록] 버튼이 보이면 로드 완료)"""
        self.wait.until(EC.visibility_of_element_located(self.TOOLS_LIST_LINK))

    def click_tools_list_link(self):
        """[도구 목록] 클릭 → 도구 목록 페이지로 이동"""
        self.click(self.TOOLS_LIST_LINK)

    def wait_for_tools_list_url(self):
        """도구 목록 URL로 이동할 때까지 대기 후 현재 URL 반환"""
        expected_url = self.tools_list_url.rstrip("/")
        self.wait.until(
            lambda d: d.current_url.rstrip("/") == expected_url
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
        self.wait.until(EC.visibility_of_element_located(self.FORM))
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

    def open_class_info_tab_for_edit(self):
        """
        [수업 정보 입력] 탭을 항상 클릭한 뒤 폼 로드까지 대기

        ensure_class_info_tab()와의 차이:
          - ensure: 이미 수업 정보 탭이면 클릭 생략
          - open:   학생 정보 탭에서 돌아오거나 2·3회차 수정처럼
                    '탭 전환 동작 자체'를 검증·수행할 때 사용 (TD-002, TD-003, TD-007)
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

        return modify_clicked

    def wait_for_student_step_loaded(self):
        """학생 정보 입력 및 생성 탭으로 이동했는지 대기"""
        self.wait.until(lambda d: self.is_tab_selected(self.STUDENT_INFO_TAB_NAME))

    def get_displayed_class_info(self):
        """학생 정보 탭 상단에 표시된 수업 정보 반환"""
        self.wait_for_student_step_loaded()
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

    def get_request_action_button(self, button_text):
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

    # --- TD-004: 학생 정보 입력 해피케이스 ---

    def fill_student_name_and_save(self, name):
        """학생 이름 입력 후 저장"""
        self.wait.until(EC.element_to_be_clickable(self.STUDENT_NAME_FIELD)).click()
        self.driver.switch_to.active_element.send_keys(name)
        self.click(self.STUDENT_NAME_SAVE_BUTTON)

    def fill_keyword_and_save(self, keyword):
        """활동 키워드 팝업 → 직접 입력 → 추가 → 저장"""
        self.wait.until(EC.element_to_be_clickable(self.KEYWORD_BUTTON)).click()
        input_el = self.wait.until(EC.element_to_be_clickable(self.KEYWORD_DIALOG_INPUT))
        input_el.send_keys(keyword)
        self.wait.until(
            lambda d: any(
                b.text.strip() == self.ADD_BUTTON_TEXT and b.is_enabled()
                for b in d.find_elements(By.CSS_SELECTOR, "div[role='dialog'] button")
            )
        )
        for btn in self.driver.find_elements(By.CSS_SELECTOR, "div[role='dialog'] button"):
            if btn.text.strip() == self.ADD_BUTTON_TEXT and btn.is_enabled():
                btn.click()
                break
        else:
            raise RuntimeError(f"키워드 팝업에서 '{self.ADD_BUTTON_TEXT}' 버튼을 찾지 못했습니다.")
        # 추가 후 submit 저장 버튼 활성화 대기
        save_btn = self.wait.until(EC.element_to_be_clickable(self.KEYWORD_DIALOG_SAVE))
        save_btn.click()
        self.wait.until(EC.invisibility_of_element_located(self.CONFIRM_DIALOG))
        self._wait_for_keyword_chip()

    def _wait_for_keyword_chip(self):   
        """키워드 칩이 테이블에 표시될 때까지 대기"""
        def _chip_with_text(driver):
            for chip in driver.find_elements(*self.KEYWORD_CHIP_LABEL):
                if chip.text.strip() and chip.is_displayed():
                    return chip
            return False

        WebDriverWait(self.driver, 15).until(_chip_with_text)

    def save_additional_request(self, text):
        """요청사항 입력 후 저장 (저장 시 AI 생성 자동 시작)"""
        self.click_additional_request_field()
        self.type_in_request_field(text)
        self.get_request_action_button(self.SAVE_BUTTON_TEXT).click()

    def wait_for_ai_generation_complete(self, timeout=30):
        """AI 생성 로딩 스피너가 사라질 때까지 대기"""
        ai_wait = WebDriverWait(self.driver, timeout)
        try:
            WebDriverWait(self.driver, 5).until(
                EC.presence_of_element_located(self.AI_LOADING_SPINNER)
            )
        except TimeoutException:
            pass
        ai_wait.until(EC.invisibility_of_element_located(self.AI_LOADING_SPINNER))

    def get_student_name_display(self):
        """저장된 학생 이름 표시값 (마스킹 포함)"""
        return self.wait.until(EC.visibility_of_element_located(self.STUDENT_NAME_FIELD)).text.strip()

    def get_keyword_display(self):
        """저장된 활동 키워드 칩 텍스트"""
        self._wait_for_keyword_chip()
        for chip in self.driver.find_elements(*self.KEYWORD_CHIP_LABEL):
            text = chip.text.strip()
            if text:
                return text
        raise RuntimeError("활동 키워드 칩 텍스트를 찾지 못했습니다.")

    def get_request_display(self):
        """저장된 추가 요청사항 표시 텍스트"""
        return self.wait.until(EC.visibility_of_element_located(self.REQUEST_DISPLAY)).text.strip()

    def get_ai_result_display(self):
        """AI 생성 결과 표시 텍스트"""
        return self.wait.until(EC.visibility_of_element_located(self.AI_RESULT_DISPLAY)).text.strip()
