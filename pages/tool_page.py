# -*- coding: utf-8 -*-
"""
도구 목록 페이지의 탐색 및 이동을 담당하는 Page Object 클래스.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from .base_page import BasePage


class ToolPage(BasePage):
    """AI Helpy Chat 도구 목록 탐색 클래스"""

    # 도구 목록 페이지 Locators
    TOOLS_PAGE_TITLE = (By.CSS_SELECTOR, "h2.MuiTypography-root.MuiTypography-body1")
    tool_behavior = (By.CSS_SELECTOR, "a[href*='1beee8e2-9e5c-478f-bfc2-d98ce34a8240']")

    def __init__(self, driver, base_url):
        super().__init__(driver)
        self.base_url = base_url

    def open(self):
        """도구 목록 페이지로 이동"""
        self.driver.get(f"{self.base_url}/ai-helpy-chat/tools")

    def is_tools_page_loaded(self):
        """도구 목록 페이지 로드 여부 확인"""
        try:
            element = self.wait.until(EC.visibility_of_element_located(self.TOOLS_PAGE_TITLE))
            return element.text == "도구 목록"
        except TimeoutException:
            return False
        
    def click_behavior_tool(self):
        """행동특성 및 종합의견 도구 카드를 클릭합니다."""
        if not self.is_tools_page_loaded():
            raise Exception("도구 목록 페이지가 로드되지 않았습니다.")
        
        self.click(self.tool_behavior)