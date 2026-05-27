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
    HELP_TOOLTIP_CLOSE = (By.CSS_SELECTOR, "button.MuiIconButton-root:has(svg[data-testid='xmark-largeIcon'])")  # div[role='tooltip'] 토큰 안내 팝업 좌측 하단의 X(닫기) 버튼 위치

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

    def dismiss_help_tooltip_if_visible(self):
        """
        도구 목록, 세부 도구 화면에 뜨는 토큰 안내창을 닫아줌

        메인화면 좌측 사이드바 -> [도구]로 이동한 뒤 `div[role='tooltip']` 팝업이
        학생 입력, 버튼 클릭 등을 가로막을 수 있어 도구 진입 확인 후 클릭 전에 호출하기
        만약 툴팁이 없으면 아무것도 하지 않음

        사용 예시를 보고 싶다면 tool_detail_page.py에 def wait_for_page_loaded(self):가 정의된 부분을 참고

        Returns:
            True — [X]를 찾아 닫음
            False — 닫을 tooltip 없음
        """
        for btn in self.driver.find_elements(By.CSS_SELECTOR, "button.MuiIconButton-root:has(svg[data-testid='xmark-largeIcon'])"):
            if btn.is_displayed() and btn.is_enabled():
                btn.click()
                return True
        return False

