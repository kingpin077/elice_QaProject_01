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
    TOOL_CARD = staticmethod(lambda index: (By.CSS_SELECTOR, f".virtuoso-grid-item[data-index='{index}']"))
    SIDEBAR_TOOLS_BTN = (By.CSS_SELECTOR, "a:has(svg[data-testid='screwdriver-wrenchIcon'])")

    def __init__(self, driver, base_url):
        super().__init__(driver)
        self.base_url = base_url

    def open(self):
        """사이드바 '도구' 버튼 클릭으로 도구 목록 페이지 진입"""
        self.click(self.SIDEBAR_TOOLS_BTN)

    def is_tools_page_loaded(self):
        """도구 목록 페이지 로드 여부 확인"""
        try:
            element = self.wait.until(EC.visibility_of_element_located(self.TOOLS_PAGE_TITLE))
            return element.text == "도구 목록"
        except TimeoutException:
            return False

    def click_tool_by_index(self, index):
        """data-index로 도구 카드 클릭 (0~5)"""
        self.click(self.TOOL_CARD(index))


