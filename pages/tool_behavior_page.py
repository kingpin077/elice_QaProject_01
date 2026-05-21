from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from .base_page import BasePage
from .tool_page import ToolPage

class ToolBehaviorPage(BasePage):
    """행동특성 및 종합의견 세부 페이지의 액션을 정의하는 클래스"""

    #[TB-001]-----------------------------------------------------------------------------------------------
    SCHOOL_LEVEL_COMBOBOX = (By.CSS_SELECTOR, "div[role='combobox'][class*='MuiSelect-select']")
    DROPDOWN_OPTIONS = (By.CSS_SELECTOR, "ul[role='listbox'] li")
    NEXT_BUTTON = (By.CSS_SELECTOR, "button[type='submit'][form='student_record_generation']")
    #[TB-002]-----------------------------------------------------------------------------------------------
    ADD_STUDENT_BUTTON = (By.CSS_SELECTOR, "button[class*='MuiButton-outlinedSecondary']")
    STUDENT_NAME_TRIGGER = (By.CSS_SELECTOR, "p")
    STUDENT_NAME_INPUT = (By.CSS_SELECTOR, "td input, .MuiTableCell-root input")
    KEYWORD_SELECT_TRIGGER = (By.CSS_SELECTOR, "div[role='button'], .MuiSelect-select")
    KEYWORD_CHIP_BUTTONS = (By.CSS_SELECTOR, "div.MuiBox-root button")
    MODAL_SAVE_BUTTON = (By.CSS_SELECTOR, "button")
    AI_RESULT_CELL = (By.CSS_SELECTOR, "table tbody tr td:nth-last-child(1)")

    def __init__(self, driver, base_url):
        super().__init__(driver)
        self.base_url = base_url
        self.tool_page = ToolPage(driver, base_url) # ToolPage 인스턴스 생성

    def navigate_to_tool_behavior_page(self):
        """도구 목록을 거쳐서 이 행동특성 페이지까지 진입하는 허브 메서드"""
        self.tool_page.open()                     # 1. 도구 목록 이동
        self.tool_page.click_behavior_tool()       # 2. 행동특성 카드 클릭
        
    #[TB-001]-------------------------------------------------------------------------------------------------
        self.wait.until(EC.visibility_of_element_located(self.SCHOOL_LEVEL_COMBOBOX))

    def select_school_level(self, level_name):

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

    # ==========================================
    # [최종] 2단계: 액션 및 검증 메서드
    # ==========================================
    def add_new_student(self, name):
        """[학생 추가] -> 이름 영역 클릭 -> 입력 -> 행 저장까지 완료합니다."""
        # 1. 학생 추가 버튼 클릭
        student_btn = self.wait.until(EC.element_to_be_clickable(self.ADD_STUDENT_BUTTON))
        student_btn.click()
        print("[액션] 학생 추가 버튼을 클릭했습니다.")
                
        # 2. 이름 안내 문구 클릭하여 입력창 활성화
        name_trigger = self.wait.until(EC.element_to_be_clickable(self.STUDENT_NAME_TRIGGER))
        name_trigger.click()
        
        # 3. 활성화된 인풋창에 이름 입력
        self.enter_text(self.STUDENT_NAME_INPUT, name)
        print(f"[액션] 학생 이름 '{name}'을(를) 입력했습니다.")

        # 4. 행 하단에 나타난 파란색 [저장] 버튼 클릭하여 확정
        row_save = self.wait.until(EC.element_to_be_clickable(self.ROW_SAVE_BUTTON))
        row_save.click()
        print("[액션] 이름 입력 행의 [저장] 버튼을 눌러 확정했습니다.")

    def select_activity_keywords(self, keywords_list):
        """키워드 선택창을 열고 최대 3개의 키워드를 선택한 뒤 팝업을 저장합니다."""
        # 1. '키워드를 선택해주세요' 영역 클릭하여 모달 팝업 오픈
        trigger_btn = self.wait.until(EC.element_to_be_clickable(self.KEYWORD_SELECT_TRIGGER))
        trigger_btn.click()
        print("[액션] 활동 키워드 선택 팝업을 열었습니다.")
        
        # 2. 팝업 내부의 키워드 칩 버튼들이 로드될 때까지 대기
        self.wait.until(EC.visibility_of_element_located(self.KEYWORD_CHIP_BUTTONS))
        chips = self.driver.find_elements(*self.KEYWORD_CHIP_BUTTONS)
        
        # 3. 인자로 받은 키워드 리스트와 매칭되는 칩 클릭 (최대 3개)
        selected_count = 0
        for keyword in keywords_list:
            for chip in chips:
                if keyword in chip.text:
                    chip.click()
                    selected_count += 1
                    print(f" -> 키워드 선택: {keyword}")
                    break
            if selected_count >= 3:
                break
                
        # 4. 모달 팝업 내부의 [저장] 버튼 클릭
        modal_save = self.wait.until(EC.element_to_be_clickable(self.MODAL_SAVE_BUTTON))
        modal_save.click()
        print("[액션] 팝업의 [저장] 버튼을 클릭했습니다.")
        
        # 모달이 완벽히 닫힐 때까지 대기하여 세션 안정성 확보
        self.wait.until(EC.invisibility_of_element(modal_save))

    def verify_ai_generation_result(self, timeout=30):
        """AI 생성 결과가 '-'에서 문장 형태로 도출될 때까지 기다리고 검증합니다."""
        self.wait.until(EC.visibility_of_element_located(self.AI_RESULT_CELL))
        
        import time
        start_time = time.time()
        
        print("[대기] AI 생성 결과를 받아오는 중입니다...", end="", flush=True)
        while time.time() - start_time < timeout:
            result_text = self.driver.find_element(*self.AI_RESULT_CELL).text.strip()
            # 기본값인 대시(-) 혹은 빈값이 아니라 실제 글자가 채워졌는지 확인
            if result_text != "" and result_text != "-":
                print("\n[검증 성공] AI 생성 결과가 정상적으로 노출됩니다!")
                print(f" -> 결과 데이터 요약: {result_text[:40]}...")
                return result_text
            print(".", end="", flush=True)
            time.sleep(1)
            
        raise TimeoutError(f"\n[검증 실패] {timeout}초 대기했으나 AI 생성 결과가 완료되지 않았습니다.")
