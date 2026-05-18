from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from .base_page import BasePage
from .tool_page import ToolPage

class ToolBehaviorPage(BasePage):
    """행동특성 및 종합의견 세부 페이지의 액션을 정의하는 클래스"""

    #[TB-001]
    SCHOOL_LEVEL_COMBOBOX = (By.CSS_SELECTOR, "div[role='combobox'][class*='MuiSelect-select']")
    DROPDOWN_OPTIONS = (By.CSS_SELECTOR, "ul[role='listbox'] li")
    NEXT_BUTTON = (By.CSS_SELECTOR, "button[type='submit'][form='student_record_generation']")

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