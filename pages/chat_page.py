"""
헬피챗 메인 채팅 화면의 UI 요소와 액션을 정의한 Page Object Model 클래스.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException
from .base_page import BasePage
from pathlib import Path
import time

class ChatPage(BasePage):
    """헬피챗 메시지 전송 및 응답 확인 클래스"""

    # 채팅 관련 Locators
    CHAT_INPUT = (By.CSS_SELECTOR, "textarea[name='input']") # 메시지 입력창
   # SVG 태그 특성을 고려한 XPATH 로케이터 적용
    SEND_BUTTON = (By.XPATH, "//button[.//*[local-name()='svg' and @data-testid='arrow-upIcon']]") # 전송 버튼
    
    # AI 응답 관련 Locators
    AI_MESSAGE_CONTENT = (By.CSS_SELECTOR, "div.elice-aichat__markdown[data-status='complete']") # AI의 답변 텍스트 박스

    # 사이드바 검색 버튼
    SIDEBAR_MENU_BUTTON = (
        By.CSS_SELECTOR,
        "div[role='button'].MuiListItemButton-root"
    )

    # 좌측 사이드바 메뉴 항목들
    SIDEBAR_MENU_ITEMS = (
        By.CSS_SELECTOR,
        "a.MuiButtonBase-root.MuiListItemButton-root"
    )

    # 좌측 사이드바 검색 기록 바로가기 항목들
    SIDEBAR_HISTORY_ITEMS = (
        By.CSS_SELECTOR,
        "a.MuiListItemButton-root[href*='/ai-helpy-chat/chats/']"
    )

    # 채팅 왼쪽 + 버튼
    PLUS_BUTTON_ICON = (
        By.CSS_SELECTOR,
        "svg[data-testid='plusIcon']"
    )

    # + 버튼 클릭 후 노출되는 메뉴 항목들
    PLUS_MENU_ITEMS = (
        By.CSS_SELECTOR,
        "li[role='menuitem']"
    )

    # AI가 생성한 이미지
    GENERATED_IMAGES = (
        By.CSS_SELECTOR,
        "div[data-variant='assistant'] img[src]"
    )





    
    def __init__(self, driver):
        super().__init__(driver)
        self.long_wait = WebDriverWait(driver, 200)

    def send_message(self, message):
        """텍스트 영역에 메시지를 입력하고 전송 버튼을 클릭합니다."""
        self.enter_text(self.CHAT_INPUT, message)
        self.click(self.SEND_BUTTON)

    def wait_for_ai_response(self):
        """
        AI의 응답이 화면에 완전히 노출될 때까지 대기하고, 해당 텍스트를 반환합니다.
        스트리밍 생성이 완료된(data-status='complete') 메시지를 타겟팅합니다.
        """
        # 생성 완료(data-status='complete')된 메시지가 화면에 노출될 때까지 대기
        response_element = self.long_wait.until(EC.visibility_of_element_located(self.AI_MESSAGE_CONTENT))
        
        # 텍스트 반환
        return response_element.text
    
    def click_search_button(self):
        """사이드바에 '검색' 버튼을 클릭합니다."""
        self.click(self.SIDEBAR_MENU_BUTTON)


    def click_new_chat_button(self):
        """좌측 사이드바의 '새 대화' 버튼을 클릭합니다."""
        menu_items = self.wait.until(
        EC.presence_of_all_elements_located(self.SIDEBAR_MENU_ITEMS)
    )

        for item in menu_items:
            if item.text.strip() == "새 대화":
                self.driver.execute_script("arguments[0].click();", item)
                return

        raise NoSuchElementException("'새 대화' 버튼을 찾을 수 없습니다.")
    
    

    def click_first_sidebar_history_item(self):
        """좌측 사이드바 대화 기록 목록 중 첫 번째 항목을 클릭하고, 해당 URL을 반환합니다."""
        history_items = self.wait.until(
            EC.presence_of_all_elements_located(self.SIDEBAR_HISTORY_ITEMS)
        )

        first_item = history_items[0]
        target_url = first_item.get_attribute("href")

        self.driver.execute_script("arguments[0].click();", first_item)

        return target_url
    

    def click_plus_button(self):
        """채팅 입력창 왼쪽의 + 버튼을 클릭합니다."""
        plus_button = self.wait.until(
            EC.element_to_be_clickable(self.PLUS_BUTTON_ICON)
        )

        plus_button.click()


    def click_image_generation_menu(self):
        """+ 버튼 클릭 후 노출되는 메뉴에서 '이미지 생성'을 클릭합니다."""
        menu_items = self.wait.until(
            EC.presence_of_all_elements_located(self.PLUS_MENU_ITEMS)
        )

        for item in menu_items:
            for item in menu_items:
                if item.text.strip() == "이미지 생성":
                    item.click()
                    return

            
        raise NoSuchElementException("'이미지 생성' 메뉴를 찾을 수 없습니다.")
        

    def click_ppt_generation_menu(self):
        """+ 버튼 클릭 후 노출되는 메뉴에서 'PPT 생성'을 클릭합니다."""
        menu_items = self.wait.until(
            EC.presence_of_all_elements_located(self.PLUS_MENU_ITEMS)
        )

        for item in menu_items:
            if item.text.strip() == "PPT 생성":
                    item.click()
                    return
            
        raise NoSuchElementException("'PPT 생성' 메뉴를 찾을 수 없습니다.")
    
    
    def get_generated_image_count(self):
        """AI가 생성한 이미지 개수를 반환합니다."""
        return len(self.driver.find_elements(*self.GENERATED_IMAGES))


    def wait_for_generated_image_count_increased(self, before_count):
        """AI 생성 이미지 개수가 증가할 때까지 대기합니다."""
        self.long_wait.until(
            lambda driver: len(driver.find_elements(*self.GENERATED_IMAGES)) > before_count
        )
