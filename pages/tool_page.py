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

    def click_tool_by_ident(self, tool_ident):
        """data-ai-tool-ident 속성으로 도구 카드 클릭"""
        locator = (By.CSS_SELECTOR, f"a:has(svg[data-ai-tool-ident='{tool_ident}'])")
        self.click(locator)

