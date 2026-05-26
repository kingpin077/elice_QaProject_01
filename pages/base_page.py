"""
모든 Page Object가 상속받는 최상위 부모 클래스.
공통 동작(클릭, 입력 등)과 명시적 대기를 래핑합니다.
"""

import os
import time
import base64
import math
from selenium.webdriver.common.keys import Keys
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
        """요소가 화면에 보일 때까지 대기 후 기존 값을 지우고 텍스트를 입력합니다."""
        element = self.wait.until(EC.visibility_of_element_located(locator))
        element.click()
        element.send_keys(Keys.CONTROL, 'a')
        element.send_keys(Keys.DELETE)
        element.send_keys(text)

    def save_full_page_screenshot(self, file_name, folder_name="screenshots"):
        """현재 브라우저 화면을 스크린샷으로 저장하고 파일 경로를 반환합니다."""
        os.makedirs(folder_name, exist_ok=True)

        screenshot_path = os.path.join(folder_name, file_name)

        # 기존 브라우저 크기 저장
        original_size = self.driver.get_window_size()

        # 페이지 전체 너비와 높이 가져오기
        full_width = self.driver.execute_script(
            "return Math.max(document.body.scrollWidth, document.documentElement.scrollWidth);"
        )
        full_height = self.driver.execute_script(
            "return Math.max(document.body.scrollHeight, document.documentElement.scrollHeight);"
        )

        # 브라우저 창을 전체 페이지 크기로 변경
        self.driver.set_window_size(full_width, full_height)

        time.sleep(1)

        # 전체 화면 스크린샷 저장
        self.driver.save_screenshot(screenshot_path)

        # 원래 브라우저 크기로 복구
        self.driver.set_window_size(original_size["width"], original_size["height"])

        return screenshot_path

