# -*- coding: utf-8 -*-
"""
내 에이전트 페이지의 UI 요소와 액션을 정의한 Page Object 클래스.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException, StaleElementReferenceException
from .base_page import BasePage


class MyAgentsPage(BasePage):
    """내 에이전트 페이지 조작 클래스"""

    BACK_BTN           = (By.CSS_SELECTOR, "a.MuiIconButton-root[href='/ai-helpy-chat/agents']")
    MAKE_AGENT_BTN     = (By.CSS_SELECTOR, "a[href='/ai-helpy-chat/agents/builder']")
    AGENT_CARD         = (By.CSS_SELECTOR, "a.MuiCard-root[href*='/agents/']")
    EDIT_BTN           = (By.CSS_SELECTOR, "button:has(svg[data-testid='penIcon'])")
    DELETE_BTN         = (By.CSS_SELECTOR, "button:has(svg[data-testid='trashIcon'])")
    SCROLL_AREA        = (By.CSS_SELECTOR, "[data-virtuoso-scroller='true']")
    DELETE_CONFIRM_BTN = (By.CSS_SELECTOR, "[role='dialog'] button.MuiButton-containedError")

    def __init__(self, driver, base_url):
        super().__init__(driver)
        self.base_url = base_url

    def click_back(self):
        """뒤로가기 버튼 클릭 → 에이전트 탐색 페이지로 복귀 대기"""
        self.click(self.BACK_BTN)
        self.wait.until(lambda d: "/mine" not in d.current_url)

    def click_make_agent(self):
        """만들기 버튼 클릭 → 에이전트 빌더 페이지 이동 대기"""
        self.click(self.MAKE_AGENT_BTN)
        self.wait.until(EC.url_contains("/builder"))

    def scroll_to_bottom(self):
        """에이전트 목록 스크롤을 끝까지 내림"""
        scroller = WebDriverWait(self.driver, 30).until(EC.presence_of_element_located(self.SCROLL_AREA))
        self.driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", scroller)

    def scroll_to_top(self):
        """에이전트 목록 스크롤을 맨 위로 올림"""
        scroller = WebDriverWait(self.driver, 30).until(EC.presence_of_element_located(self.SCROLL_AREA))
        self.driver.execute_script("arguments[0].scrollTop = 0", scroller)

    def find_agent_card(self, name, timeout=30):
        """이름으로 에이전트 카드 요소 반환, 없으면 None — 상하 스크롤 폴링 탐색"""
        def _scroll_and_find(driver):
            scroller = driver.find_elements(*self.SCROLL_AREA)
            for scroll_top in (0, 999999):
                if scroller:
                    driver.execute_script(f"arguments[0].scrollTop = {scroll_top}", scroller[0])
                try:
                    for card in driver.find_elements(*self.AGENT_CARD):
                        if name in card.text:
                            return card
                except StaleElementReferenceException:
                    pass
            return None

        try:
            return WebDriverWait(self.driver, timeout).until(_scroll_and_find)
        except TimeoutException:
            return None

    def is_agent_visible(self, name):
        """이름으로 에이전트 카드 노출 여부 반환 — 삭제 확인용 짧은 timeout"""
        return self.find_agent_card(name, timeout=5) is not None

    def click_edit(self, name):
        """에이전트 카드의 수정(펜) 버튼 클릭 → 빌더 페이지 이동 대기"""
        card = self.find_agent_card(name)
        assert card is not None, f"에이전트 '{name}'을 목록에서 찾을 수 없습니다."
        card.find_element(*self.EDIT_BTN).click()
        self.wait.until(EC.url_contains("/builder"))

    def click_delete(self, name):
        """에이전트 카드의 삭제(휴지통) 버튼 클릭 → 삭제 확인 다이얼로그 대기"""
        card = self.find_agent_card(name)
        assert card is not None, f"에이전트 '{name}'을 목록에서 찾을 수 없습니다."
        card.find_element(*self.DELETE_BTN).click()
        self.wait.until(EC.visibility_of_element_located(self.DELETE_CONFIRM_BTN))

    def confirm_delete(self):
        """삭제 확인 다이얼로그에서 '삭제' 버튼 클릭 → 다이얼로그 닫힘 대기"""
        self.click(self.DELETE_CONFIRM_BTN)
        self.wait.until(EC.invisibility_of_element_located(self.DELETE_CONFIRM_BTN))

    def delete_agent(self, name):
        """내 에이전트 목록에서 스크롤로 찾아 삭제 후 목록 새로고침"""
        self.scroll_to_bottom()
        self.click_delete(name)
        self.confirm_delete()
        self.scroll_to_top()
        self.scroll_to_bottom()
