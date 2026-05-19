"""
헬피챗 채팅 전송 및 AI 응답 기능에 대한 UI 시나리오 테스트 스크립트.
"""

import pytest
import allure
import logging
from pages.chat_page import ChatPage
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.support import expected_conditions as EC

logger = logging.getLogger(__name__)

QA_TEST_MESSAGE = "QA에 대해 30자 이내로 설명해줘"


@allure.feature("채팅 기능")
@allure.story("메시지 전송 및 응답")
class TestChat:
    """채팅 기능 검증 테스트 스위트"""

    @allure.title("[CH-001] 일반 질문 응답")
    def test_send_chat_and_receive_response(self, logged_in_driver): # 'logged_in_driver'를 주입받기
        """
        [CH-001] 정상적으로 로그인한 사용자는 헬피챗에서 메시지를 전송하고 AI의 응답을 받을 수 있어야 한다.
        """
        # 1. Page Object 초기화 (로그인 픽스처 주입)
        chat_page = ChatPage(logged_in_driver)
        
        # 2. 테스트 액션(Test Action): 메시지 전송
        # 사전 조건(로그인)은 픽스처가 대신 해주므로 바로 메인 로직 시작
        chat_page.send_message(QA_TEST_MESSAGE)
        
        # 3. 검증(Assertion): AI 응답 대기 및 확인
        response_text = chat_page.wait_for_ai_response()
        
        # 응답이 정상적으로 돌아왔는지 확인 (빈 문자열이 아님을 검증)
        assert response_text is not None, "AI 응답 요소를 찾을 수 없습니다."
        assert len(response_text.strip()) > 0, "AI 응답 텍스트가 비어있습니다."
        
        logger.info(f"전송한 메시지: {QA_TEST_MESSAGE}")
        logger.info(f"AI 응답 내용: {response_text}")



    @allure.title("[CH-015] 검색했던 질문 불러오기")
    def test_find_history_by_clicking_history_item(self, logged_in_driver):
        """
        [CH-015] 검색탭에서 질문을 검색했을 때 “QA에 대해 30자 이내로 설명해줘“가 존재해야 한다.
        """

        chat_page = ChatPage(logged_in_driver)

        chat_page.send_message(QA_TEST_MESSAGE)

        chat_page.wait_for_ai_response()

        chat_page.click_search_button()

        # 검색 도구 내 기록들
        history_items = chat_page.wait.until(
        EC.presence_of_all_elements_located(
            (By.CSS_SELECTOR, "div[role='dialog'] a[href*='/ai-helpy-chat/chats/']")
        )
        )

        for item in history_items:
            if QA_TEST_MESSAGE in item.text:

                # 클릭할 기록의 URL 저장
                target_url = item.get_attribute("href")

                # 검색 기록 클릭
                logged_in_driver.execute_script("arguments[0].click();", item)

                # 클릭한 기록의 URL로 이동했는지 확인
                chat_page.wait.until(
                    lambda driver: driver.current_url == target_url
                )

                current_url = logged_in_driver.current_url

                assert current_url == target_url, (
                    f"대화 기록 상세 페이지로 이동하지 않았습니다. "
                    f"현재 URL: {current_url}, 기대 URL: {target_url}"
                )

                print("\n✅ [CH-015] 검색 기록 조회 및 페이지 이동 확인 완료")

                break
        else:
            raise NoSuchElementException("'QA'가 포함된 검색 기록을 찾을 수 없습니다.")
        

    
    @allure.title("[CH-016] 검색 기능의 정확도")
    def test_find_history_by_search_keyword(self, logged_in_driver):
        """
        [CH-016] 검색탭에서 질문을 검색했을 때 “QA에 대해 설명해줘“가 존재해야 한다.
        """

        chat_page = ChatPage(logged_in_driver)

        chat_page.send_message(QA_TEST_MESSAGE)

        chat_page.wait_for_ai_response()

        chat_page.click_search_button()

        # 검색 기록 내 입력칸에 "QA에 대해 설명해줘" 입력
        search_input = chat_page.wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "input[placeholder='검색']"))
        )

        search_input.clear()
        search_input.send_keys(QA_TEST_MESSAGE)

        history_items = chat_page.wait.until(
            EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, "div[role='dialog'] a[href*='/ai-helpy-chat/chats/']")
            )
        )

        for item in history_items:
            if QA_TEST_MESSAGE in item.text:

                # 클릭할 검색 결과의 URL 저장
                target_url = item.get_attribute("href")

                # 검색 결과 클릭
                logged_in_driver.execute_script("arguments[0].click();", item)

                # 클릭한 결과의 URL로 이동했는지 확인
                chat_page.wait.until(
                    lambda driver: driver.current_url == target_url
                )

                current_url = logged_in_driver.current_url

                assert current_url == target_url, (
                    f"검색 결과 클릭 후 대화 상세 페이지로 이동하지 않았습니다. "
                    f"현재 URL: {current_url}, 기대 URL: {target_url}"
                )

                print("\n✅ [CH-016] 검색어 입력 후 검색 결과 클릭 및 페이지 이동 확인 완료")

                break
        else:
            raise NoSuchElementException(
                f"'{QA_TEST_MESSAGE}'가 포함된 검색 결과를 찾을 수 없습니다."
            )






    # @allure.title("[CH-017] 채팅 바로가기")
    # def test_find_history_by_clicking_sidebar_item(self, logged_in_driver):
    #     """
    #     [CH-017] 좌측 사이트탭에 대화 기록이 존재하고 클릭하면 이전에 했던 대화 내용과 일치한다.
    #     """

    #     chat_page = ChatPage(logged_in_driver)
    
