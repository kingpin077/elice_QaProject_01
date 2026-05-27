import logging
import os

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from .base_page import BasePage
from .tool_page import ToolPage

logger = logging.getLogger(__name__)

class ToolBehaviorPage(BasePage):
    """행동특성 및 종합의견 세부 페이지의 액션을 정의하는 클래스"""
    
    #[TB-001]-----------------------------------------------------------------------------------------------
    SCHOOL_LEVEL_COMBOBOX = (By.CSS_SELECTOR, "div[role='combobox'][class*='MuiSelect-select']")
    DROPDOWN_OPTIONS = (By.CSS_SELECTOR, "ul[role='listbox'] li")
    NEXT_BUTTON = (By.CSS_SELECTOR, "button[type='submit'][form='student_record_generation']")
    
    #[TB-002]-----------------------------------------------------------------------------------------------
    STUDENT_NAME_TRIGGER = (By.CSS_SELECTOR, "td.MuiTableCell-footer p.MuiTypography-body2[aria-hidden='false']")
    STUDENT_NAME_INPUT = (By.CSS_SELECTOR, "td.MuiTableCell-footer textarea:not([aria-hidden='true'])")
    ROW_SAVE_BUTTON = (By.CSS_SELECTOR, "button[class*='MuiButton-textPrimary']")
    KEYWORD_SELECT_TRIGGER = (By.CSS_SELECTOR, "td.MuiTableCell-footer button.MuiButtonBase-root")
    KEYWORD_DIALOG = (By.CSS_SELECTOR, "div[role='dialog']")
    KEYWORD_ACCORDION_HEADERS = (By.CSS_SELECTOR, "div[role='dialog'] div.MuiAccordionSummary-root")
    KEYWORD_CHIP_BUTTONS = (By.CSS_SELECTOR, "div[role='dialog'] div.MuiChip-root[role='button']")
    MODAL_SAVE_BUTTON = (By.CSS_SELECTOR, "div[role='dialog'] div.MuiDialogActions-root button.MuiButton-containedSecondary:not([disabled])")
    AI_RESULT_SPINNER = (By.CSS_SELECTOR, "tr.MuiTableRow-root td:nth-child(5) .MuiCircularProgress-root")
    AI_RESULT_CELL = (By.CSS_SELECTOR, "tr.MuiTableRow-root td:nth-child(5)")

    #[TB-003]------------------------------------------------------------------------------------------------
    ADD_STUDENT_BUTTON = (By.CSS_SELECTOR, "button.MuiButton-outlinedSecondary[type='button']")

    #[TB-004]-------------------------------------------------------------------------------------------------
    EXCEL_UPLOAD_BUTTON = (By.CSS_SELECTOR, "button.MuiButton-outlinedSecondary:nth-of-type(2)")
    EXCEL_FILE_INPUT = (By.CSS_SELECTOR, "input[type='file']")

    #[TB-005]-------------------------------------------------------------------------------------------------
    GENERATE_RESULT_BUTTON = (By.CSS_SELECTOR, "button.MuiButton-containedSecondary:not(.Mui-disabled)")

    #[TB-006]-------------------------------------------------------------------------------------------------
    # tool_behavior_page.py 상단 셀렉터 부분에서 이 줄만 교체
    EDIT_SCHOOL_LEVEL_BUTTON = (By.CSS_SELECTOR, "div.MuiStack-root.css-1c0gdrn button.MuiIconButton-sizeSmall")
    LESSON_INFO_TAB = (By.CSS_SELECTOR, "button[role='tab'][aria-selected='false']")
    CONFIRM_MODIFY_BUTTON = (By.CSS_SELECTOR, "div[role='dialog'] button.MuiButton-containedSecondary")
    SCHOOL_LEVEL_DISPLAY = (By.CSS_SELECTOR, "h6.MuiTypography-subtitle2")

    #[TB-007]-----------------------------------------------------------------------------------------------
    SEARCH_INPUT = (By.CSS_SELECTOR, "input[placeholder='학생 이름 검색']")
    STUDENT_NAME_CELLS = (By.CSS_SELECTOR, "tr.MuiTableRow-root td:nth-child(2)")

    
 
    def __init__(self, driver, base_url):
        super().__init__(driver)
        self.base_url = base_url
        self.tool_page = ToolPage(driver, base_url)

    def navigate_to_tool_behavior_page(self):
        """도구 목록을 거쳐서 이 행동특성 페이지까지 진입하는 허브 메서드"""
        TOOL_INDEX = 1
        self.tool_page.open()
        self.tool_page.click_tool_by_index(TOOL_INDEX)
        
    #[TB-001]-------------------------------------------------------------------------------------------------
    def select_school_level(self, level_name):
        self.wait.until(EC.visibility_of_element_located(self.SCHOOL_LEVEL_COMBOBOX))
        self.click(self.SCHOOL_LEVEL_COMBOBOX)
        self.wait.until(EC.presence_of_element_located(self.DROPDOWN_OPTIONS))
        options = self.driver.find_elements(*self.DROPDOWN_OPTIONS)
        for option in options:
            if level_name in option.text:
                option.click()
                return
        raise Exception(f"드롭다운 메뉴에서 '{level_name}'을(를) 찾을 수 없습니다.")

    def click_next(self):
        """[다음으로] 버튼을 클릭합니다."""
        self.wait.until(EC.element_to_be_clickable(self.NEXT_BUTTON))
        self.click(self.NEXT_BUTTON)

    #[TB-002]---------------------------------------------------------------------------------------------------
    def add_new_student(self, name):
        """이름 입력 -> 행 저장까지 완료합니다."""
        name_trigger = self.wait.until(EC.presence_of_element_located(self.STUDENT_NAME_TRIGGER))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", name_trigger)
        self.driver.execute_script("arguments[0].click();", name_trigger)
        
        name_input = self.wait.until(EC.presence_of_element_located(self.STUDENT_NAME_INPUT))
        self.driver.execute_script("arguments[0].focus();", name_input)
        
        try:
            name_input.clear()
            name_input.send_keys(name)
        except Exception:
            # send_keys 실패 시 JS로 직접 값 주입 및 React 이벤트 강제 발생
            self.driver.execute_script("arguments[0].value = arguments[1];", name_input, name)
            self.driver.execute_script("arguments[0].dispatchEvent(new Event('input', { bubbles: true }));", name_input)
            self.driver.execute_script("arguments[0].dispatchEvent(new Event('change', { bubbles: true }));", name_input)

        row_save = self.wait.until(EC.element_to_be_clickable(self.ROW_SAVE_BUTTON))
        try:
            row_save.click()
        except Exception:
            self.driver.execute_script("arguments[0].click();", row_save)

    def select_activity_keywords(self, keywords_list):
        """키워드 선택창을 열고, 아코디언들을 순서대로 펼친 뒤 칩들을 선택하고 팝업을 저장합니다."""
        trigger_btn = self.wait.until(EC.element_to_be_clickable(self.KEYWORD_SELECT_TRIGGER))
        trigger_btn.click()
        
        self.wait.until(EC.visibility_of_element_located(self.KEYWORD_DIALOG))
        self.wait.until(EC.presence_of_element_located(self.KEYWORD_ACCORDION_HEADERS))
        triggers = self.driver.find_elements(*self.KEYWORD_ACCORDION_HEADERS)
        
        for idx, btn in enumerate(triggers, start=1):
            try:
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
                btn.click()
                self.wait.until(EC.presence_of_element_located(self.KEYWORD_CHIP_BUTTONS))
            except Exception as e:
                logger.warning(f" -> {idx}번째 탭 클릭 중 예외 발생 (패스): {e}")

        self.wait.until(EC.presence_of_element_located(self.KEYWORD_CHIP_BUTTONS))
        chips = self.driver.find_elements(*self.KEYWORD_CHIP_BUTTONS)
        
        selected_count = 0
        for keyword in keywords_list:
            match_found = False
            for chip in chips:
                if keyword.strip() in chip.text.strip():
                    self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", chip)
                    chip.click()
                    selected_count += 1
                    self.wait.until(EC.presence_of_element_located(self.MODAL_SAVE_BUTTON))
                    match_found = True
                    break
            if not match_found:
                logger.warning(f"화면에서 '{keyword}' 키워드를 찾지 못했습니다.")
            if selected_count >= 3:
                break
                
        if selected_count == 0:
            raise AssertionError("활동 키워드가 하나도 선택되지 않아 저장 버튼이 활성화되지 않았습니다.")

        modal_save = self.wait.until(EC.element_to_be_clickable(self.MODAL_SAVE_BUTTON))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", modal_save)
        self.driver.execute_script("arguments[0].click();", modal_save)
        self.wait.until(EC.invisibility_of_element(modal_save))

    def verify_ai_generation_result(self, timeout=60):
        """AI 생성 결과가 스피너에서 완성 문장으로 바뀔 때까지 대기하고 검증합니다."""
        from selenium.webdriver.support.ui import WebDriverWait
        long_wait = WebDriverWait(self.driver, timeout)

        # 스피너가 나타날 때까지 대기
        long_wait.until(EC.presence_of_element_located(self.AI_RESULT_SPINNER))
        # 스피너가 사라질 때까지 대기
        long_wait.until(EC.invisibility_of_element_located(self.AI_RESULT_SPINNER))

        cells = self.driver.find_elements(*self.AI_RESULT_CELL)
        for cell in cells:
            result_text = cell.text.strip()
            if result_text in ("", "-", "요청사항을 입력해주세요."):
                continue
            logger.info(f"[검증 성공] AI 생성 결과:\n{result_text}")
            return result_text
    
        raise Exception("AI 생성 결과를 찾을 수 없습니다.")

    #[TB-003]------------------------------------------------------------------------------------
    def get_student_count_text(self):
        """'총 N명' 텍스트를 가져옵니다."""
        self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR,
            "div.MuiStack-root:has(input[type='text'].MuiInputBase-input) p.MuiTypography-body2")))
        elements = self.driver.find_elements(By.CSS_SELECTOR,
            "div.MuiStack-root:has(input[type='text'].MuiInputBase-input) p.MuiTypography-body2")
        return elements[1].text.strip()

    def try_add_student_without_keyword(self, try_count=3):
        """키워드 없는 학생이 있을 때 학생 추가 버튼을 여러 번 눌러도 추가가 안 됨을 검증합니다."""
        before_text = self.get_student_count_text()
        logger.info(f"[확인] 버튼 클릭 전 학생 수: {before_text}")

        for i in range(1, try_count + 1):
            btn = self.wait.until(EC.element_to_be_clickable(self.ADD_STUDENT_BUTTON))
            btn.click()
            logger.info(f"[액션] 학생 추가 버튼 {i}번째 클릭 시도")

        after_text = self.get_student_count_text()
        logger.info(f"[확인] 버튼 클릭 후 학생 수: {after_text}")
        return before_text, after_text

    #[TB-004]---------------------------------------------------------------------------------------------------
    def upload_student_excel(self, file_path):
        """학생 정보 엑셀 업로드 버튼 클릭 → 파일 선택 → 저장까지 완료합니다."""
        excel_btn = self.wait.until(EC.element_to_be_clickable(self.EXCEL_UPLOAD_BUTTON))
        excel_btn.click()
        logger.info("[액션] 학생 정보 엑셀 업로드 버튼을 클릭했습니다.")

        file_input = self.wait.until(EC.presence_of_element_located(self.EXCEL_FILE_INPUT))
        file_input.send_keys(file_path)
        logger.info(f"[액션] 파일을 선택했습니다: {file_path}")

        MODAL_SAVE = (By.CSS_SELECTOR, "div[role='dialog'] div.MuiDialogActions-root button.MuiButton-containedSecondary")
        modal_save = self.wait.until(EC.element_to_be_clickable(MODAL_SAVE))
        self.driver.execute_script("arguments[0].click();", modal_save)
        logger.info("[액션] 저장 버튼을 클릭했습니다.")
        self.wait.until(EC.invisibility_of_element(modal_save))

    def verify_students_uploaded(self, expected_names, before_text):
        from selenium.webdriver.support.ui import WebDriverWait
        long_wait = WebDriverWait(self.driver, 30)
        long_wait.until(lambda driver: self.get_student_count_text() != before_text)

        for name in expected_names:
            first_char = name[0]
            long_wait.until(EC.presence_of_element_located(
                (By.CSS_SELECTOR, "tr.MuiTableRow-root td:nth-child(2)")
            ))
            student_cells = self.driver.find_elements(By.CSS_SELECTOR, "tr.MuiTableRow-root td:nth-child(2)")
            found = any(first_char in cell.text for cell in student_cells)
            assert found, f"[실패] '{name}' 학생이 목록에 없습니다."
            logger.info(f"[검증 성공] '{name}' 학생이 목록에 존재합니다.")

    #[TB-005]-------------------------------------------------------------------------------------------------
    def click_generate_result(self):
        """생성 결과 받기 버튼을 클릭합니다."""
        btn = self.wait.until(EC.element_to_be_clickable(self.GENERATE_RESULT_BUTTON))
        self.driver.execute_script("arguments[0].click();", btn)
        logger.info("[액션] 생성 결과 받기 버튼을 클릭했습니다.")

    def verify_result_file_downloaded(self, download_dir):
        """다운로드 폴더에 xlsx 파일이 생성될 때까지 대기하고 검증합니다."""
        self.wait.until(lambda driver: any(
            f.endswith(".xlsx") for f in os.listdir(download_dir)
        ))
        files = [f for f in os.listdir(download_dir) if f.endswith(".xlsx")]
        assert len(files) > 0, "[실패] 다운로드된 xlsx 파일이 없습니다."
        logger.info(f"[검증 성공] 다운로드된 파일 확인: {files[0]}")
        return files[0]
    
    #[TB-006]-----------------------------------------------------------------------------------------------
    def click_edit_school_level_icon(self):
        """학교급 옆 연필 아이콘을 클릭해 수업 정보 입력 탭으로 이동합니다."""
        btn = self.wait.until(EC.element_to_be_clickable(self.EDIT_SCHOOL_LEVEL_BUTTON))
        self.driver.execute_script("arguments[0].click();", btn)
        logger.info("[액션] 학교급 수정 아이콘을 클릭했습니다.")
 
    def click_lesson_info_tab(self):
        """수업 정보 입력 탭을 직접 클릭합니다."""
        tab = self.wait.until(EC.element_to_be_clickable(self.LESSON_INFO_TAB))
        tab.click()
        logger.info("[액션] 수업 정보 입력 탭을 클릭했습니다.")
 
    def confirm_modify_popup(self):
        """'수정하기' 확인 팝업에서 수정하기 버튼을 클릭합니다."""
        btn = self.wait.until(EC.element_to_be_clickable(self.CONFIRM_MODIFY_BUTTON))
        self.driver.execute_script("arguments[0].click();", btn)
        self.wait.until(EC.invisibility_of_element(btn))
        logger.info("[액션] 수업 정보 수정 팝업에서 '수정하기'를 클릭했습니다.")
 
    def get_current_school_level(self):
        """현재 표시된 학교급 텍스트를 반환합니다."""
        from selenium.webdriver.support.ui import WebDriverWait
        long_wait = WebDriverWait(self.driver, 15)
        # 텍스트가 실제로 채워질 때까지 대기
        long_wait.until(lambda d: d.find_element(By.CSS_SELECTOR, "h6.MuiTypography-subtitle2").text.strip() != "")
        el = self.driver.find_element(By.CSS_SELECTOR, "h6.MuiTypography-subtitle2")
        return el.text.strip()
    
    #[TB-007]-----------------------------------------------------------------------------------------------
    def search_student(self, keyword):
        """검색창에 키워드를 입력합니다."""
        from selenium.webdriver.common.keys import Keys
        search_input = self.wait.until(EC.element_to_be_clickable(self.SEARCH_INPUT))
        search_input.click()
        # 기존 값 완전히 지우기
        search_input.send_keys(Keys.CONTROL + "a")
        search_input.send_keys(Keys.DELETE)
        # 한 글자씩 입력 (React onChange 트리거)
        for char in keyword:
            search_input.send_keys(char)
        import time; time.sleep(0.8)
        logger.info(f"[액션] 검색창에 '{keyword}'를 입력했습니다.")
 
    def get_visible_student_names(self):
        """현재 테이블에 표시된 학생 이름 텍스트 목록을 반환합니다."""
        try:
            cells = self.driver.find_elements(*self.STUDENT_NAME_CELLS)
            return [cell.text.strip() for cell in cells if cell.text.strip()]
        except Exception:
            return []
 
    def get_visible_student_count(self):
        """현재 테이블에 표시된 학생 수를 반환합니다."""
        cells = self.driver.find_elements(*self.STUDENT_NAME_CELLS)
        return len([c for c in cells if c.text.strip()])
    
   