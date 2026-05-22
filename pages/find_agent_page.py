# -*- coding: utf-8 -*-
"""
에이전트 탐색 / 에이전트 만들기 페이지의 UI 요소와 액션을 정의한 Page Object 클래스.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from .base_page import BasePage


class FindAgentPage(BasePage):
    """에이전트 탐색 페이지 조작 클래스"""

    SIDEBAR_BTN    = (By.CSS_SELECTOR, "a[href='/ai-helpy-chat/agents']")
    PAGE_TITLE     = (By.CSS_SELECTOR, "h2.MuiTypography-root.MuiTypography-body1")
    SEARCH_INPUT   = (By.CSS_SELECTOR, "input[placeholder='AI 에이전트 검색']")
    AGENT_CARD     = (By.CSS_SELECTOR, ".virtuoso-grid-item")
    MAKE_AGENT_BTN = (By.CSS_SELECTOR, "a[href='/ai-helpy-chat/agents/builder']")
    MY_AGENTS_BTN  = (By.CSS_SELECTOR, "a[href='/ai-helpy-chat/agents/mine']")

    def __init__(self, driver, base_url):
        super().__init__(driver)
        self.base_url = base_url

    def open(self):
        """사이드바 '에이전트 탐색' 버튼 클릭으로 에이전트 탐색 페이지 진입"""
        self.click(self.SIDEBAR_BTN)
        self.wait.until(EC.visibility_of_element_located(self.SEARCH_INPUT))

    def is_page_loaded(self):
        """에이전트 탐색 페이지 로드 여부 확인"""
        try:
            element = self.wait.until(EC.visibility_of_element_located(self.PAGE_TITLE))
            return element.text == "에이전트 탐색"
        except TimeoutException:
            return False

    def is_search_input_visible(self):
        """검색 입력창 노출 여부 반환"""
        try:
            self.wait.until(EC.visibility_of_element_located(self.SEARCH_INPUT))
            return True
        except TimeoutException:
            return False

    def has_agent_cards(self):
        """에이전트 카드 목록 노출 여부 반환 (1개 이상)"""
        try:
            self.wait.until(EC.visibility_of_element_located(self.AGENT_CARD))
            return len(self.driver.find_elements(*self.AGENT_CARD)) > 0
        except TimeoutException:
            return False

    def click_make_agent(self):
        """'만들기' 버튼 클릭 → 에이전트 빌더 페이지 이동 대기"""
        self.click(self.MAKE_AGENT_BTN)
        self.wait.until(EC.url_contains("/builder"))

    def click_my_agents(self):
        """'내 에이전트' 버튼 클릭 → 내 에이전트 페이지 이동 대기"""
        self.click(self.MY_AGENTS_BTN)
        self.wait.until(EC.url_contains("/agents/mine"))


class AgentBuilderPage(BasePage):
    """에이전트 만들기 페이지 조작 클래스"""

    BACK_BTN = (By.CSS_SELECTOR, "button[aria-label='뒤로가기']")

    def __init__(self, driver, base_url):
        super().__init__(driver)
        self.base_url = base_url

    def click_back(self):
        """뒤로가기 버튼 클릭 → 에이전트 탐색 페이지로 복귀 대기"""
        self.click(self.BACK_BTN)
        self.wait.until(lambda d: "/builder" not in d.current_url)
