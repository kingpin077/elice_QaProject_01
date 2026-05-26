# -*- coding: utf-8 -*-
"""
에이전트 탐색 페이지의 UI 요소와 액션을 정의한 Page Object 클래스.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException, StaleElementReferenceException
from .base_page import BasePage


class FindAgentPage(BasePage):
    """에이전트 탐색 페이지 조작 클래스"""

    SIDEBAR_BTN    = (By.CSS_SELECTOR, "a[href='/ai-helpy-chat/agents']")
    PAGE_TITLE     = (By.CSS_SELECTOR, "h2.MuiTypography-root.MuiTypography-body1")
    SEARCH_INPUT   = (By.CSS_SELECTOR, "input[placeholder='AI 에이전트 검색']")
    AGENT_CARD     = (By.CSS_SELECTOR, ".virtuoso-grid-item")
    MAKE_AGENT_BTN    = (By.CSS_SELECTOR, "a[href='/ai-helpy-chat/agents/builder']")
    MY_AGENTS_BTN     = (By.CSS_SELECTOR, "a[href='/ai-helpy-chat/agents/mine']")
    SCROLL_AREA       = (By.CSS_SELECTOR, "main [data-virtuoso-scroller='true']")
    ELLIPSIS_BTN      = (By.CSS_SELECTOR, "button:has(svg[data-testid='ellipsis-verticalIcon'])")
    DELETE_MENU_ITEM  = (By.CSS_SELECTOR, "li[role='menuitem']:has(svg[data-testid='trashIcon'])")
    DELETE_CONFIRM_BTN = (By.CSS_SELECTOR, "[role='dialog'] button.MuiButton-containedError")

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

    def scroll_to_bottom(self):
        """에이전트 목록 스크롤을 끝까지 내림"""
        scroller = WebDriverWait(self.driver, 30).until(EC.presence_of_element_located(self.SCROLL_AREA))
        self.driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", scroller)

    def scroll_to_top(self):
        """에이전트 목록 스크롤을 맨 위로 올림"""
        scroller = WebDriverWait(self.driver, 30).until(EC.presence_of_element_located(self.SCROLL_AREA))
        self.driver.execute_script("arguments[0].scrollTop = 0", scroller)

    def is_agent_visible(self, name):
        """이름으로 에이전트 카드 노출 여부 반환"""
        try:
            self.wait.until(EC.presence_of_element_located(self.AGENT_CARD))
        except TimeoutException:
            return False
        return any(name in card.text for card in self.driver.find_elements(*self.AGENT_CARD))

    def wait_until_agent_visible(self, name, timeout=60):
        """에이전트가 탐색 목록에 나타날 때까지 스크롤하며 폴링 (서버 반영 지연 대응)"""
        def _scroll_and_check(driver):
            scrollers = driver.find_elements(*self.SCROLL_AREA)
            if scrollers:
                driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", scrollers[0])
            try:
                return any(name in card.text for card in driver.find_elements(*self.AGENT_CARD))
            except StaleElementReferenceException:
                return False  # Virtuoso 재렌더링으로 stale 시 다음 폴링에서 재시도
        try:
            WebDriverWait(self.driver, timeout).until(_scroll_and_check)
            return True
        except TimeoutException:
            return False

    def click_delete(self, name):
        """에이전트 카드를 스크롤하며 찾아 줄임 메뉴(···) → 삭제 항목 클릭 → 다이얼로그 대기"""
        def _scroll_find_and_click(driver):
            scrollers = driver.find_elements(*self.SCROLL_AREA)
            if scrollers:
                driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", scrollers[0])
            try:
                for card in driver.find_elements(*self.AGENT_CARD):
                    if name in card.text:
                        card.find_element(*self.ELLIPSIS_BTN).click()
                        return True
            except StaleElementReferenceException:
                return False
            return False

        WebDriverWait(self.driver, 60).until(_scroll_find_and_click)
        self.wait.until(EC.visibility_of_element_located(self.DELETE_MENU_ITEM))
        self.click(self.DELETE_MENU_ITEM)
        self.wait.until(EC.visibility_of_element_located(self.DELETE_CONFIRM_BTN))

    def confirm_delete(self):
        """삭제 확인 다이얼로그에서 '삭제' 버튼 클릭 → 다이얼로그 닫힘 대기"""
        self.click(self.DELETE_CONFIRM_BTN)
        self.wait.until(EC.invisibility_of_element_located(self.DELETE_CONFIRM_BTN))

    def delete_agent(self, name):
        """에이전트 탐색 목록에서 스크롤로 찾아 삭제까지 완료"""
        self.click_delete(name)
        self.confirm_delete()
