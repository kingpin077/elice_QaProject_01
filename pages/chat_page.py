"""
헬피챗 메인 채팅 화면의 UI 요소와 액션을 정의한 Page Object Model 클래스.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from selenium.webdriver.common.action_chains import ActionChains
from .base_page import BasePage
from pathlib import Path
from datetime import datetime
import os

class ChatPage(BasePage):
    """헬피챗 메시지 전송 및 응답 확인 클래스"""

    # 채팅 관련 Locators
    CHAT_INPUT = (By.CSS_SELECTOR, "textarea[name='input']") # 메시지 입력창

   # SVG 태그 특성을 고려한 XPATH 로케이터 적용
    SEND_BUTTON = (By.CSS_SELECTOR, "form svg[data-icon='arrow-up']") # 전송 버튼

    # AI 응답 관련 Locators
    AI_MESSAGE_CONTENT = (By.CSS_SELECTOR, "div.elice-aichat__markdown[data-status='complete']") # AI의 답변 텍스트 박스

    # 사이드바 검색 버튼
    SIDEBAR_MENU_BUTTON = (By.CSS_SELECTOR, "div[role='button'].MuiListItemButton-root")

    # 좌측 사이드바 메뉴 항목들
    SIDEBAR_MENU_ITEMS = (By.CSS_SELECTOR, "a.MuiButtonBase-root.MuiListItemButton-root")

    # 좌측 사이드바 검색 기록 바로가기 항목들
    SIDEBAR_HISTORY_ITEMS = (By.CSS_SELECTOR, "a.MuiListItemButton-root[href*='/ai-helpy-chat/chats/']")

    # 채팅 왼쪽 + 버튼
    PLUS_BUTTON_ICON = (By.CSS_SELECTOR, "svg[data-testid='plusIcon']")

    # + 버튼 클릭 후 노출되는 메뉴 항목들
    PLUS_MENU_ITEMS = (By.CSS_SELECTOR, "li[role='menuitem']")

    # AI가 생성한 이미지
    GENERATED_IMAGES = (By.CSS_SELECTOR, "div[data-variant='assistant'] img[src]")

    # PPT 생성 결과 받기 버튼
    PPT_RESULT_BUTTON = (By.CSS_SELECTOR,"button.MuiLoadingButton-root[type='button']")

    # 좌측 사이드바 대화 기록 더보기 아이콘
    SIDEBAR_HISTORY_MORE_BUTTON = (By.CSS_SELECTOR, "aside button:has(svg[data-icon='ellipsis-vertical'])")

    # 더보기 메뉴 항목들
    MENU_ITEMS = (By.CSS_SELECTOR, "li[role='menuitem']")

    # 삭제 확인 모달 버튼들
    DIALOG_BUTTONS = (By.CSS_SELECTOR, "div[role='dialog'] button")

    # 파일 업로드 input
    FILE_UPLOAD_INPUT = (By.CSS_SELECTOR, "input[type='file']")

    # 업로드된 파일명이 표시될 수 있는 후보 요소들
    UPLOADED_FILE_NAME_CANDIDATES = (By.CSS_SELECTOR, "div, span, p, button")

    


    def __init__(self, driver):
        super().__init__(driver)
        self.long_wait = WebDriverWait(driver, 200)

    def send_message(self, message):
        """텍스트 영역에 메시지를 입력하고 전송 버튼을 클릭합니다."""
        self.enter_text(self.CHAT_INPUT, message)
        self.click(self.SEND_BUTTON)

    def wait_for_ai_response(self):
        """
        화면에 표시된 완료 상태의 AI 응답을 기다리고 텍스트를 반환합니다.

        새 메시지 전송 이후 생성된 응답을 구분하지 않으므로,
        채팅 전송 테스트에서는 wait_for_new_ai_response(before_count) 사용을 권장합니다.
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
        menu_items = self.wait.until(EC.presence_of_all_elements_located(self.SIDEBAR_MENU_ITEMS))

        for item in menu_items:
            if item.text.strip() == "새 대화":
                self.driver.execute_script("arguments[0].click();", item)
                return

        raise NoSuchElementException("'새 대화' 버튼을 찾을 수 없습니다.")
    
    

    def click_first_sidebar_history_item(self):
        """좌측 사이드바 대화 기록 목록 중 첫 번째 항목을 클릭하고, 해당 URL을 반환합니다."""
        history_items = self.wait.until(EC.presence_of_all_elements_located(self.SIDEBAR_HISTORY_ITEMS))

        first_item = history_items[0]
        target_url = first_item.get_attribute("href")

        self.driver.execute_script("arguments[0].click();", first_item)

        return target_url
    

    def click_plus_button(self):
        """채팅 입력창 왼쪽의 + 버튼을 클릭합니다."""
        plus_button = self.wait.until(EC.element_to_be_clickable(self.PLUS_BUTTON_ICON))

        plus_button.click()


    def click_image_generation_menu(self):
        """+ 버튼 클릭 후 노출되는 메뉴에서 '이미지 생성'을 클릭합니다."""
        menu_items = self.wait.until(EC.presence_of_all_elements_located(self.PLUS_MENU_ITEMS))

        for item in menu_items:
            if item.text.strip() == "이미지 생성":
                item.click()
                return

        raise NoSuchElementException("'이미지 생성' 메뉴를 찾을 수 없습니다.")
        

    def click_ppt_generation_menu(self):
        """+ 버튼 클릭 후 노출되는 메뉴에서 'PPT 생성'을 클릭합니다."""
        menu_items = self.wait.until(EC.presence_of_all_elements_located(self.PLUS_MENU_ITEMS))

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
        self.long_wait.until(lambda driver: len(driver.find_elements(*self.GENERATED_IMAGES)) > before_count)

    def is_latest_generated_image_loaded(self, driver):
        """가장 마지막 생성 이미지가 완전히 로딩됐는지 확인합니다."""
        images = driver.find_elements(*self.GENERATED_IMAGES)

        if not images:
            return False

        # 맨 마지막 이미지 하나만 가져옴
        last_image = images[-1]

        return (
            last_image.is_displayed()
            and last_image.get_property("complete")
            and last_image.size["width"] > 0
            and last_image.size["height"] > 0
        )

    def wait_for_latest_generated_image_loaded(self):
        """가장 마지막 생성 이미지가 완전히 로딩될 때까지 대기합니다."""
        self.long_wait.until(self.is_latest_generated_image_loaded)


    # next(..., None) => 조건에 맞는 버튼을 찾으면 첫 번째 버튼을 반환하고,못 찾으면 None을 반환
    def wait_for_ppt_result_button_ready(self):
        """PPT 생성 결과 받기 버튼이 활성화될 때까지 대기합니다."""
        return self.long_wait.until(
            lambda driver: next(
                (
                    button for button in driver.find_elements(*self.PPT_RESULT_BUTTON)
                    if button.is_displayed()
                    and button.is_enabled()
                    and "생성 결과 받기" in button.text
                    and button.get_attribute("disabled") is None
                    and button.get_attribute("aria-disabled") != "true"
                ),
                None
            )
        )
    
    def get_chat_screenshot_folder(self):
        """채팅 스크린샷 저장 폴더 경로를 반환합니다."""
        project_root = Path(__file__).resolve().parents[1]

        screenshot_folder = project_root / "test_results_file" / "test_chat_screenshots"
        screenshot_folder.mkdir(parents=True, exist_ok=True)

        return screenshot_folder

    def save_full_page_screenshot(self, file_name):
        """채팅 화면 전체 스크린샷을 시간 표시가 포함된 파일명으로 저장합니다."""
        screenshot_folder = self.get_chat_screenshot_folder()

        # 파일명과 확장자 분리
        file_path = Path(file_name)

        # 현재 시간 문자열 생성
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # 확장자가 없으면 기본 확장자를 .png로 지정
        suffix = file_path.suffix if file_path.suffix else ".png"

        # 기존 파일명 뒤에 시간 추가
        screenshot_name = f"{file_path.stem}_{timestamp}{suffix}"

        screenshot_path = screenshot_folder / screenshot_name

        # 기존 브라우저 크기 저장
        original_size = self.driver.get_window_size()

        # 페이지 전체 너비와 높이 가져오기
        full_width = self.driver.execute_script("return Math.max(document.body.scrollWidth, document.documentElement.scrollWidth);")
        full_height = self.driver.execute_script("return Math.max(document.body.scrollHeight, document.documentElement.scrollHeight);")

        try:
            # 브라우저 창을 전체 페이지 크기로 변경
            self.driver.set_window_size(full_width, full_height)

            # 스크린샷 저장
            self.driver.save_screenshot(str(screenshot_path))

        finally:
            # 스크린샷 저장 중 오류가 나도 브라우저 크기는 복구
            self.driver.set_window_size(
                original_size["width"],
                original_size["height"]
            )

        return screenshot_path
    
    def get_completed_ai_response_count(self):
        """생성 완료된 AI 응답 개수를 반환합니다."""
        return len(self.driver.find_elements(*self.AI_MESSAGE_CONTENT))


    def wait_for_new_ai_response(self, before_count):
        """이전보다 생성 완료된 AI 응답 개수가 증가할 때까지 기다리고, 마지막 응답 텍스트를 반환합니다."""
        self.long_wait.until(lambda driver: len(driver.find_elements(*self.AI_MESSAGE_CONTENT)) > before_count)

        response_elements = self.driver.find_elements(*self.AI_MESSAGE_CONTENT)
        latest_response = response_elements[-1]

        self.long_wait.until(
            lambda driver: latest_response.is_displayed()
            and latest_response.text.strip() != ""
        )

        return latest_response.text
    
    def get_first_sidebar_history_href_or_none(self, timeout=3):
        """좌측 사이드바 최신 대화 기록 href를 반환하고, 없으면 None을 반환합니다."""
        short_wait = WebDriverWait(self.driver, timeout)

        try:
            history_items = short_wait.until(EC.presence_of_all_elements_located(self.SIDEBAR_HISTORY_ITEMS))

            if not history_items:
                return None

            return history_items[0].get_attribute("href")

        except TimeoutException:
            return None


    def click_element_by_text(self, locator, text):
        """CSS locator로 찾은 요소 중 지정한 텍스트와 일치하는 요소를 클릭합니다."""
        target = self.wait.until(
            lambda driver: next(
                (
                    element for element in driver.find_elements(*locator)
                    if element.is_displayed()
                    and element.is_enabled()
                    and element.text.strip() == text
                ),
                None
            )
        )

        self.driver.execute_script("arguments[0].click();", target)


    def delete_latest_chat_if_created(self, before_first_href):
        """테스트로 새로 생성된 최신 대화 기록이 있으면 삭제합니다."""
        current_first_href = self.get_first_sidebar_history_href_or_none()

        if current_first_href is None:
            return False

        if current_first_href == before_first_href:
            return False

        history_items = self.wait.until(EC.presence_of_all_elements_located(self.SIDEBAR_HISTORY_ITEMS))

        first_history = history_items[0]

        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", first_history)

        ActionChains(self.driver).move_to_element(first_history).perform()

        more_button = self.wait.until(
            lambda driver: next(
                (
                    button for button in driver.find_elements(*self.SIDEBAR_HISTORY_MORE_BUTTON)
                    if button.is_displayed()
                    and button.is_enabled()
                ),
                None
            )
        )

        self.driver.execute_script("arguments[0].click();", more_button)

        self.click_element_by_text(self.MENU_ITEMS, "삭제")

        self.click_element_by_text(self.DIALOG_BUTTONS, "삭제")

        self.wait.until(lambda driver: self.get_first_sidebar_history_href_or_none() != current_first_href)

        return True
    
    def click_file_upload_menu(self):
        """+ 버튼 클릭 후 노출되는 메뉴에서 '파일 업로드'를 클릭합니다."""
        menu_items = self.wait.until(EC.visibility_of_all_elements_located(self.PLUS_MENU_ITEMS))

        for item in menu_items:
            menu_text = item.text.strip()

            if menu_text in ["파일 업로드"]:
                item.click()
                return

        raise NoSuchElementException("'파일 업로드' 메뉴를 찾을 수 없습니다.")
    
    def upload_file(self, file_path):
        """채팅 입력창에 파일을 업로드합니다."""
        # 파일 존재여부 확인
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"업로드할 파일을 찾을 수 없습니다: {file_path}")

        self.click_plus_button()
        self.click_file_upload_menu()

        file_input = self.wait.until(EC.presence_of_element_located(self.FILE_UPLOAD_INPUT))

        file_input.send_keys(file_path)

    def wait_for_uploaded_file_name(self, file_name):
        """업로드된 파일명이 화면에 노출될 때까지 대기합니다."""

        # WebDriverWait.until()에 전달할 조건 함수
        # 파일명이 보이면 해당 element를 반환하고, 아직 없으면 False를 반환함
        def find_uploaded_file_name(driver):
            elements = driver.find_elements(*self.UPLOADED_FILE_NAME_CANDIDATES)

            for element in elements:
                try:
                    if element.is_displayed() and file_name in element.text:
                        return element
                except Exception:
                    continue

            return False

        return self.wait.until(find_uploaded_file_name)