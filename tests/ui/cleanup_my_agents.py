# -*- coding: utf-8 -*-
"""
내 에이전트 페이지의 모든 에이전트를 삭제하는 정리 스크립트.
테스트 실패로 남은 에이전트를 일괄 삭제할 때 사용.

실행: pytest tests/ui/cleanup_my_agents.py -v -s
"""

import logging
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException, StaleElementReferenceException
from pages.search_agent_page import FindAgentPage
from pages.search_agent_my_page import MyAgentsPage

logger = logging.getLogger(__name__)

_AGENT_CARD        = (By.CSS_SELECTOR, "a.MuiCard-root[href*='/agents/']")
_DELETE_BTN        = (By.CSS_SELECTOR, "button:has(svg[data-testid='trashIcon'])")
_DELETE_CONFIRM    = (By.CSS_SELECTOR, "[role='dialog'] button.MuiButton-containedError")


def test_cleanup_all_my_agents(logged_in_driver, base_url):
    driver = logged_in_driver
    wait   = WebDriverWait(driver, 10)

    search_agent_page = FindAgentPage(driver, base_url)
    my_agents_page  = MyAgentsPage(driver, base_url)

    search_agent_page.open()
    search_agent_page.click_my_agents()

    deleted_count = 0

    for _ in range(200):  # 최대 200개, 무한루프 방지
        my_agents_page.scroll_to_top()
        my_agents_page.scroll_to_bottom()
        try:
            wait.until(EC.presence_of_element_located(_AGENT_CARD))
        except TimeoutException:
            pass

        cards = driver.find_elements(*_AGENT_CARD)
        if not cards:
            break

        card      = cards[0]
        card_name = card.text.split('\n')[0].strip()

        try:
            delete_btn = card.find_element(*_DELETE_BTN)
            driver.execute_script("arguments[0].click()", delete_btn)

            confirm_btn = wait.until(EC.element_to_be_clickable(_DELETE_CONFIRM))
            driver.execute_script("arguments[0].click()", confirm_btn)
            wait.until(EC.invisibility_of_element_located(_DELETE_CONFIRM))

            deleted_count += 1
            logger.info(f"[{deleted_count}] '{card_name}' 삭제 완료")

        except (TimeoutException, StaleElementReferenceException) as e:
            logger.warning(f"'{card_name}' 처리 중 오류({type(e).__name__}), 재시도")
            continue

    logger.info(f"정리 완료 — 총 {deleted_count}개 에이전트 삭제")

"""곧 지울 예정"""