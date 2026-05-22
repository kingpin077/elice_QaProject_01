import time

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from .base_page import BasePage
from .tool_page import ToolPage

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
    STUDENT_ROW = (By.CSS_SELECTOR, "tr.MuiTableRow-root.MuiTableRow-hover")

    def __init__(self, driver, base_url):
        super().__init__(driver)
        self.base_url = base_url
        self.tool_page = ToolPage(driver, base_url) # ToolPage 인스턴스 생성

    def navigate_to_tool_behavior_page(self):
        TOOL_INDEX = 1
        """도구 목록을 거쳐서 이 행동특성 페이지까지 진입하는 허브 메서드"""
        self.tool_page.open()                     # 1. 도구 목록 이동
        self.tool_page.click_tool_by_index(TOOL_INDEX)       # 2. 행동특성 카드 클릭
        
    #[TB-001]-------------------------------------------------------------------------------------------------

    def select_school_level(self, level_name):
        self.wait.until(EC.visibility_of_element_located(self.SCHOOL_LEVEL_COMBOBOX))
        # 1. 먼저 학교급 선택 콤보박스를 클릭하여 드롭다운 메뉴를 엽니다.
        self.click(self.SCHOOL_LEVEL_COMBOBOX)
        
        # 2. 드롭다운 옵션(초/중/고)들이 화면에 나타날 때까지 대기합니다.
        self.wait.until(EC.presence_of_element_located(self.DROPDOWN_OPTIONS))
        options = self.driver.find_elements(*self.DROPDOWN_OPTIONS)
        
        # 3. 옵션들을 돌면서 입력받은 텍스트('초등학교' 등)와 일치하는 요소를 찾아 클릭합니다.
        for option in options:
            if level_name in option.text:
                option.click()
                return
                
        raise Exception(f"드롭다운 메뉴에서 '{level_name}'을(를) 찾을 수 없습니다. 오타를 확인해 주세요.")

    def click_next(self):
        """[다음으로] 버튼을 클릭합니다."""
        self.wait.until(EC.element_to_be_clickable(self.NEXT_BUTTON))
        self.click(self.NEXT_BUTTON)

    #[TB-002]---------------------------------------------------------------------------------------------------
            
    def add_new_student(self, name):
        """이름 입력 -> 행 저장까지 완료합니다."""
                
        # 2. 이름 입력 textarea가 나타나면 '클릭'해서 포커스를 주고 글자 입력
        name_trigger = self.wait.until(EC.presence_of_element_located(self.STUDENT_NAME_TRIGGER))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", name_trigger)
        self.driver.execute_script("arguments[0].click();", name_trigger)
        print("[액션] 이름 입력 트리거 영역을 클릭했습니다.")
        #time.sleep(0.5)
        name_input = self.wait.until(EC.presence_of_element_located(self.STUDENT_NAME_INPUT))
        self.driver.execute_script("arguments[0].focus();", name_input)
        
        try:
            # 일반적인 방식 시도
            name_input.clear()
            name_input.send_keys(name)
        except Exception:
            print("[⚠️ 경고] 일반적인 send_keys가 먹히지 않아 JS 포커스 및 입력을 시도합니다.")
            self.driver.execute_script("arguments[0].value = arguments[1];", name_input, name)
            self.driver.execute_script("arguments[0].dispatchEvent(new Event('input', { bubbles: true }));", name_input)
            self.driver.execute_script("arguments[0].dispatchEvent(new Event('change', { bubbles: true }));", name_input)
        
        print(f"[액션] 학생 이름 '{name}'을(를) 입력했습니다.")

        # 3. 행 하단에 나타난 파란색 [저장] 버튼 클릭하여 이름 확정
        row_save = self.wait.until(EC.element_to_be_clickable(self.ROW_SAVE_BUTTON))
        try:
            row_save.click()
        except Exception:
            self.driver.execute_script("arguments[0].click();", row_save)
            
        print("[액션] 이름 입력 행의 [저장] 버튼을 눌러 확정했습니다.")

    def select_activity_keywords(self, keywords_list):
        """키워드 선택창을 열고, 아코디언들을 순서대로 펼친 뒤 칩들을 선택하고 팝업을 저장합니다."""
        # 1. '키워드를 선택해주세요' 버튼 클릭하여 모달 열기
        trigger_btn = self.wait.until(EC.element_to_be_clickable(self.KEYWORD_SELECT_TRIGGER))
        trigger_btn.click()
        print("[액션] 활동 키워드 선택 팝업을 열었습니다.")
        
        self.wait.until(EC.visibility_of_element_located(self.KEYWORD_DIALOG))

        self.wait.until(EC.presence_of_element_located(self.KEYWORD_ACCORDION_HEADERS))
        triggers = self.driver.find_elements(*self.KEYWORD_ACCORDION_HEADERS)
        
        # 3. 모든 대분류 아코디언 영역을 순서대로 클릭하여 하위 칩 전부 오픈
        print(f"[액션] 총 {len(triggers)}개의 대분류 메뉴를 순서대로 클릭하여 펼칩니다.")
        for idx, btn in enumerate(triggers, start=1):
            try:
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
                btn.click()
                #time.sleep(0.3)  # 아코디언 애니메이션 오픈 대기
            except Exception as e:
                print(f" -> {idx}번째 탭 클릭 중 예외 발생 (패스): {e}")

        # 4. 활성화된 전체 세부 키워드 칩(div[role='button'])들을 새로 수집
        self.wait.until(EC.presence_of_element_located(self.KEYWORD_CHIP_BUTTONS))
        chips = self.driver.find_elements(*self.KEYWORD_CHIP_BUTTONS)
        
        # 5. 인자로 받은 키워드들과 화면 칩들의 내부 텍스트를 대조하여 클릭 (최대 3개)
        selected_count = 0
        for keyword in keywords_list:
            match_found = False
            for chip in chips:
                if keyword.strip() in chip.text.strip():
                    self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", chip)
                    chip.click()
                    selected_count += 1
                    print(f" -> 키워드 선택 완료: {keyword}")
                    time.sleep(0.5)
                    match_found = True
                    break
            if not match_found:
                print(f" [경고] 화면에서 '{keyword}' 키워드를 찾지 못했습니다.")
                
            if selected_count >= 3:
                break
                
        if selected_count == 0:
            raise AssertionError("활동 키워드가 하나도 선택되지 않아 저장 버튼이 활성화되지 않았습니다.")
        
        # ✅ 칩 선택 후 버튼 활성화 대기 시간 추가
        time.sleep(1.0)  # 상태 반영 대기

        # 6. 모든 선택을 마치고 팝업 내부 우측 하단의 [저장] 버튼 클릭
        modal_save = self.wait.until(EC.element_to_be_clickable(self.MODAL_SAVE_BUTTON))
        # 모달이 완벽히 화면에서 사라질 때까지 대기
        # ✅ 버튼 상태 출력 (디버깅용)
        print(f"[디버그] 저장 버튼 disabled 속성: {modal_save.get_attribute('disabled')}")
        print(f"[디버그] 저장 버튼 클래스: {modal_save.get_attribute('class')}")
        print(f"[디버그] 선택된 키워드 수: {selected_count}")
        # ✅ JS 강제 스크롤 + 클릭
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", modal_save)
        time.sleep(0.3)
        self.driver.execute_script("arguments[0].click();", modal_save)
        print("[액션] 팝업 내부의 [저장] 버튼을 클릭했습니다.")
        
        self.wait.until(EC.invisibility_of_element(modal_save))
        #time.sleep(1.0)

    def verify_ai_generation_result(self, timeout=60):  # timeout도 60초로 늘림
        start_time = time.time()
    
        print("[대기] AI 생성 결과를 받아오는 중입니다...", end="", flush=True)
        while time.time() - start_time < timeout:
            # SPINNER = (...) 이 줄 삭제하고
            spinners = self.driver.find_elements(*self.AI_RESULT_SPINNER)
        
            if len(spinners) == 0:
            # 스피너 없으면 생성 완료 → 텍스트 가져오기
                cells = self.driver.find_elements(*self.AI_RESULT_CELL)
                for cell in cells:
                    result_text = cell.text.strip()
                    if result_text in ("", "-", "요청사항을 입력해주세요."):
                        continue
                    print("\n[검증 성공] AI 생성 결과가 정상적으로 노출됩니다!")
                    print(f" -> 전체 결과 문장:\n{result_text}")
                    return result_text
            
            print(".", end="", flush=True)
            #time.sleep(1)
        
        raise Exception(f"\n[검증 실패] {timeout}초 대기했으나 AI 생성 결과가 완료되지 않았습니다.")
    
    #[TB-003]------------------------------------------------------------------------------------
    def get_student_count_text(self):
        """'총 N명' 텍스트를 가져옵니다."""
        elements = self.driver.find_elements(By.CSS_SELECTOR, "div.MuiStack-root:has(input[type='text'].MuiInputBase-input) p.MuiTypography-body2")
        return elements[1].text.strip()
        
        #search_input = self.driver.find_element(By.CSS_SELECTOR, "input[placeholder='학생 이름 검색']")
        #count_el = search_input.find_element(By.XPATH, "./ancestor::div[contains(@class,'MuiStack-root')]/p[contains(@class,'MuiTypography-body2')]")
        #return count_el.text.strip()

    def try_add_student_without_keyword(self, try_count=3):
        """키워드 없는 학생이 있을 때 학생 추가 버튼을 여러 번 눌러도 추가가 안 됨을 검증합니다."""
    
        # 1. 클릭 전 현재 학생 수 텍스트 기록
        before_text = self.get_student_count_text()
        print(f"[확인] 버튼 클릭 전 학생 수: {before_text}")

        # 2. 학생 추가 버튼을 try_count번 클릭 시도
        for i in range(1, try_count + 1):
            btn = self.wait.until(EC.element_to_be_clickable(self.ADD_STUDENT_BUTTON))
            btn.click()
            print(f"[액션] 학생 추가 버튼 {i}번째 클릭 시도")
            time.sleep(0.5)

        # 3. 클릭 후 학생 수 재확인
        #time.sleep(1.0)
        after_text = self.get_student_count_text()
        print(f"[확인] 버튼 클릭 후 학생 수: {after_text}")

        return before_text, after_text