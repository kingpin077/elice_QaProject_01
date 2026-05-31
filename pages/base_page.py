"""
모든 Page Object가 상속받는 최상위 부모 클래스.
공통 동작(클릭, 입력 등)과 명시적 대기를 래핑합니다.
"""

from pathlib import Path
from datetime import datetime
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class BasePage:
    """모든 페이지 객체의 부모 클래스"""
    def __init__(self, driver):
        self.driver = driver
        # 명시적 대기(Explicit Wait) 10초 공통 설정
        self.wait = WebDriverWait(driver, 10)

    def click(self, locator):
        """요소가 클릭 가능해질 때까지 대기 후 클릭합니다."""
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def enter_text(self, locator, text):
        """요소가 화면에 보일 때까지 대기 후 텍스트를 입력합니다."""
        element = self.wait.until(EC.visibility_of_element_located(locator))
        element.clear()
        element.send_keys(text)

    def get_screenshot_folder(self):
        """공통 스크린샷 저장 폴더 경로를 반환합니다."""
        project_root = Path(__file__).resolve().parents[1]

        screenshot_folder = project_root / "test_results_file" / "test_screenshots"
        screenshot_folder.mkdir(parents=True, exist_ok=True)

        return screenshot_folder

    def save_full_page_screenshot(self, file_name):
        """현재 화면 전체 스크린샷을 시간 표시가 포함된 파일명으로 저장합니다."""
        screenshot_folder = self.get_screenshot_folder()

        file_path = Path(file_name)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        suffix = file_path.suffix if file_path.suffix else ".png"

        screenshot_name = f"{file_path.stem}_{timestamp}{suffix}"
        screenshot_path = screenshot_folder / screenshot_name

        original_size = self.driver.get_window_size()

        full_width = self.driver.execute_script("return Math.max(document.body.scrollWidth, document.documentElement.scrollWidth);")
        full_height = self.driver.execute_script("return Math.max(document.body.scrollHeight, document.documentElement.scrollHeight);")

        try:
            self.driver.set_window_size(full_width, full_height)
            self.driver.save_screenshot(str(screenshot_path))

        finally:
            self.driver.set_window_size(
                original_size["width"],
                original_size["height"]
            )

        return screenshot_path