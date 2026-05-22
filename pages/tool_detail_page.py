# -*- coding: utf-8 -*-
"""
도구 - 세부 특기사항 페이지의 UI 요소와 액션을 정의한 Page Object 클래스.

구성:
  - TD-001: [도구 목록] 버튼 클릭 → 도구 목록 페이지 이동
  - TD-002: 수업 정보 입력 후 [다음으로] 이동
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
    TOOLS_LIST_PATH = "/ai-helpy-chat/tools"

    # TD-001: [도구 목록] 링크
    TOOLS_LIST_LINK = (By.CSS_SELECTOR, "a[href='/ai-helpy-chat/tools']")

    # TD-002: 수업 정보 입력 탭·폼
    TAB = (By.CSS_SELECTOR, "[role='tablist'] [role='tab']")
    CLASS_INFO_TAB_NAME = "수업 정보 입력"
    STUDENT_INFO_TAB_NAME = "학생 정보 입력 및 생성"
    FORM = (By.CSS_SELECTOR, "form#student_evaluation")
    SELECT_COMBOBOX = (By.CSS_SELECTOR, "form#student_evaluation div[role='combobox'].MuiSelect-select")
    LISTBOX_OPTION = "ul[role='listbox'] li[data-value='{}']"
    SUBJECT_INPUT = (By.CSS_SELECTOR, "input[placeholder='과목을 선택해주세요. (직접 입력 가능)']")
    UNIT_INPUT = (By.CSS_SELECTOR, "input[name='unit']")
    NEXT_BUTTON = (By.CSS_SELECTOR, "button[type='submit'][form='student_evaluation']")
    CONFIRM_DIALOG = (By.CSS_SELECTOR, "div[role='dialog']")
    MODIFY_BUTTON_TEXT = "수정하기"
    CLASS_INFO_LABELS = ("학교급", "학년", "과목", "단원")

    def __init__(self, driver, base_url):
        super().__init__(driver)
        self.base_url = base_url

    @property
    def tools_list_url(self):
        """도구 목록 페이지 기대 URL"""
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
        수업 정보 입력 탭 활성화 후 폼 로드 대기.

        - 학생 정보 입력 및 생성 탭이 선택되어 있으면 → 수업 정보 입력 탭 클릭
        - 이미 수업 정보 입력 탭이면 → 그대로 진행
        - 수업 관련 정보 적는 폼(form#student_evaluation) 표시까지 대기

        세부 특기사항 진입 시 기존 입력 유무에 따라 시작 탭이 달라지므로
        TD-002 시작 전 [수업 정보 입력] 탭·폼 상태로 맞추기 위해 사용
        """
        if self.is_tab_selected(self.STUDENT_INFO_TAB_NAME):
            self.click_tab(self.CLASS_INFO_TAB_NAME)
            self.wait.until(lambda d: self.is_tab_selected(self.CLASS_INFO_TAB_NAME))
        self.wait.until(EC.visibility_of_element_located(self.FORM))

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
            lambda d: d.find_element(*self.SUBJECT_INPUT).get_attribute("aria-expanded") == "true"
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
        """수업 정보 입력 탭으로 이동 후 폼 로드 대기"""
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
