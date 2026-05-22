"""
헬피챗 채팅 전송 및 AI 응답 기능에 대한 UI 시나리오 테스트 스크립트.
"""

import os
import pytest
import allure
import time
import logging
from pages.chat_page import ChatPage
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.support import expected_conditions as EC
from pathlib import Path

logger = logging.getLogger(__name__)

QA_TEST_MESSAGE = "QA에 대해 30자 이내로 설명해줘"


@allure.feature("채팅 기능")
@allure.story("메시지 전송 및 응답")
class TestChat:
    """채팅 기능 검증 테스트 스위트"""

    #[CH-001]-----------------------------------------------------------------------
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

        # 5. screenshots 이미지 생성
        screenshot_path = chat_page.save_full_page_screenshot(
            "CH-001_send_chat_and_receive_response.png"
        )

        logger.info(f"전송한 메시지: {QA_TEST_MESSAGE}")
        logger.info(f"AI 응답 내용: {response_text}")

        logger.info(f"[CH-001] 스크린샷 저장 완료, 수동 검증 대기중: {screenshot_path}")
        

    #[CH-002]-----------------------------------------------------------------------
    @allure.title("[CH-002] 장문 질문 반응 테스트")
    def test_long_question_response(self, logged_in_driver):
        """
        [CH-002] 장문 질문 입력 시에도 응답이 중간에 끊기지 않고, 질문의 의도에 맞는 답변을 받을 수 있어야 한다.
        """
        LONG_QUESTION = (
        "QA 자동화 테스트를 진행하고 있습니다. "
        "사용자가 300자 이상의 긴 질문을 입력했을 때 채팅 입력창이 정상적으로 동작하는지, "
        "AI가 입력 내용을 정상적으로 인식하고 응답을 생성하는지 확인하려고 합니다. "
        "또한 긴 문장이 입력되었을 때 화면 레이아웃이 깨지지 않는지, 전송 버튼이 정상 동작하는지, "
        "응답 생성 중 로딩 상태가 표시되는지, 응답 완료 후 결과가 화면에 자연스럽게 출력되는지 확인해야 합니다. "
        "이 테스트는 자동으로 통과 여부를 판단하기보다는, 실행 후 생성된 화면을 스크린샷으로 저장하고 "
        "테스트 담당자가 결과 화면을 직접 확인하는 반자동 방식으로 수행합니다. "
        "따라서 300자 이상의 질문 입력 후 응답 결과 화면이 정상적으로 표시되는지 확인할 수 있도록 답변을 생성해주세요."
        )

        chat_page = ChatPage(logged_in_driver)

        chat_page.send_message(LONG_QUESTION)

        response_text = chat_page.wait_for_ai_response()

        # 응답 여부 확인
        assert len(response_text.strip()) > 0, "AI 응답 텍스트가 비어있습니다."

        # 5. screenshots 이미지 생성
        screenshot_path = chat_page.save_full_page_screenshot(
            "CH-002_long_question_full_response.png"
        )

        logger.info(f"[CH-002] 스크린샷 저장 완료, 수동 검증 대기중: {screenshot_path}")

    
    #[CH-003]-----------------------------------------------------------------------
    @allure.title("[CH-003] 반복 질문 프롬프트 입력")
    def test_same_question_response(self, logged_in_driver):
        """
        [CH-003] 반복 질문 입력 시에도 3번 모두 일관된 내용으로 정상 답변 받을 수 있어야 한다.
        """

        chat_page = ChatPage(logged_in_driver)

        for i in range(3):
            chat_page.send_message(QA_TEST_MESSAGE)

            response_text = chat_page.wait_for_ai_response()

            assert response_text is not None, f"{i + 1}번째 AI 응답 요소를 찾을 수 없습니다."
            assert len(response_text.strip()) > 0, f"{i + 1}번째 AI 응답 텍스트가 비어있습니다."

            screenshot_path = chat_page.save_full_page_screenshot(
                f"CH-003_same_question_response_{i + 1}.png"
            )
                
            logger.info(f"CH-003-{i + 1} 스크린샷 저장 완료: {screenshot_path}")
            
        logger.info(f"[CH-003] 스크린샷 저장 완료, 수동 검증 대기중: {screenshot_path}")



    #[CH-004]-----------------------------------------------------------------------
    @allure.title("[CH-004] 문맥 유지 테스트")
    def test_chat_context_memory_response(self, logged_in_driver):
        """
        [CH-004] 사용자가 이전 대화에서 제공한 정보를 이후 질문에서 기억하고 응답할 수 있어야 한다.
        """

        chat_page = ChatPage(logged_in_driver)

        first_message = "나는 SW QA5기야"
        second_message = "내가 SW QA 몇 기야?"

        chat_page.send_message(first_message)

        first_response = chat_page.wait_for_ai_response()

        assert first_response is not None, "첫 번째 AI 응답 요소를 찾을 수 없습니다."
        assert len(first_response.strip()) > 0, "첫 번째 AI 응답 텍스트가 비어있습니다."

        first_screenshot_path = chat_page.save_full_page_screenshot(
            "CH-004_context_memory_first_message.png"
        )

        logger.info(f"[CH-004-1차] 전송한 메시지: {first_message}")
        logger.info(f"\n✅ 1차 문맥 입력 후 스크린샷 저장 완료: {first_screenshot_path}")

        chat_page.send_message(second_message)

        second_response = chat_page.wait_for_ai_response()

        assert second_response is not None, "첫 번째 AI 응답 요소를 찾을 수 없습니다."
        assert len(second_response.strip()) > 0, "첫 번째 AI 응답 텍스트가 비어있습니다."

        second_screenshot_path = chat_page.save_full_page_screenshot(
            "CH-004_context_memory_second_question_response.png"
        )

        logger.info(f"[CH-004-2차] 전송한 메시지: {second_message}")
        logger.info(f"\n✅ 2차 문맥 확인 질문 후 스크린샷 저장 완료: {second_screenshot_path}")
        logger.info(f"[CH-004] 스크린샷 저장 완료, 수동 검증 대기중")


    # [CH-005]-----------------------------------------------------------------------
    @allure.title("[CH-005] 코드 실행 가능 테스트")
    def test_code_generation_response(self, logged_in_driver):
        """
        [CH-005] 1부터 10까지 더하는 로직을 올바르게 코드로 생성되어야 한다.
        """

        chat_page = ChatPage(logged_in_driver)

        test_message = "1부터 10까지 더하는 코드 생성해줘"

        chat_page.send_message(test_message)

        response_text = chat_page.wait_for_ai_response()

        assert response_text is not None, "AI 응답 요소를 찾을 수 없습니다."
        assert len(response_text.strip()) > 0, "AI 응답 텍스트가 비어있습니다."

        screenshot_path = chat_page.save_full_page_screenshot(
            "CH-005_code_generation_response.png"
        )

        logger.info(f"[CH-005] 전송한 메시지: {test_message}")
        logger.info(f"[CH-005] 스크린샷 저장 완료, 수동 검증 대기중: {screenshot_path}")


    #[CH-006]-----------------------------------------------------------------------
    @allure.title("[CH-006] 코드 설명 테스트")
    def test__code_explanation_response(self, logged_in_driver):
        """
        [CH-006] Python 코드 설명 올바르게 설명해야 한다.
        """
        chat_page = ChatPage(logged_in_driver)

        test_message = (
            "total = sum(range(1, 11)); print(total) 다음 Python 코드의 동작을 설명해줘. "
        )

        chat_page.send_message(test_message)

        response_text = chat_page.wait_for_ai_response()

        assert response_text is not None, "AI 응답 요소를 찾을 수 없습니다."
        assert len(response_text.strip()) > 0, "AI 응답 텍스트가 비어있습니다."

        screenshot_path = chat_page.save_full_page_screenshot(
            "CH-006_code_explanation_response.png"
        )

        logger.info(f"[CH-006] 전송한 메시지: {test_message}")
        logger.info(f"[CH-006] 스크린샷 저장 완료, 수동 검증 대기중: {screenshot_path}")


    #[CH-009], [CH-010]-----------------------------------------------------------------------
    @allure.title("[CH-009], [CH-010] 이미지 생성 및 수정 테스트")
    def test_image_response(self, logged_in_driver):
        """
        [CH-009] 요청한 이미지가 올바르게 생성되어야 한다.
        [CH-010] 이전 이미지에서 요청한대로 수정되어야 한다.
        """
        chat_page = ChatPage(logged_in_driver)

        # 플러스 버튼 클릭
        chat_page.click_plus_button()

        # 이미지 생성 클릭
        chat_page.click_image_generation_menu()

        first_message = ("고양이 이미지 생성해줘.")
        second_message = ("머리 위에 빨간 리본을 추가해줘.")

        # 1. 첫 번째 이미지 생성
        before_image_count = chat_page.get_generated_image_count()

        chat_page.send_message(first_message)

        # 이미지 수가 이전보다 증가했는지 확인
        chat_page.wait_for_generated_image_count_increased(before_image_count)

        # 이미지 생성 대기
        chat_page.wait_for_latest_generated_image_loaded()

        first_screenshot_path = chat_page.save_full_page_screenshot(
            "CH-009_first_image_response.png"
        )
        logger.info(f"[CH-009] 전송한 메시지: {first_message}")
        logger.info(f"[CH-009] 스크린샷 저장 완료 {first_screenshot_path}")

        # 이미지 수정
        before_image_count = chat_page.get_generated_image_count()

        chat_page.send_message(second_message)

        # 이미지 수가 이전보다 증가했는지 확인
        chat_page.wait_for_generated_image_count_increased(before_image_count)

        # 이미지 생성 대기
        chat_page.wait_for_latest_generated_image_loaded()

        second_screenshot_path = chat_page.save_full_page_screenshot(
            "CH-010_second_image_response.png"
        )

        logger.info(f"[CH-010] 전송한 메시지: {second_message}")
        logger.info(f"[CH-010] 스크린샷 저장 완료 {second_screenshot_path}")
        logger.info(f"[CH-010], [CH-009] 스크린샷 저장 완료, 수동 검증 대기중")


    #[CH-011]-----------------------------------------------------------------------
    @allure.title("[CH-011] PPT 생성 및 다운로드 기능 테스트")
    def test_ppt_response(self, logged_in_driver):
        """
        [CH-011] 요청한대로 PPT 생성 및 다운로드되어야 한다.
        """
        chat_page = ChatPage(logged_in_driver)

        # 플러스 버튼 클릭
        chat_page.click_plus_button()

        # ppt 생성 클릭
        chat_page.click_ppt_generation_menu()

        test_message = "QA를 설명하는 PPT 짧게 생성해줘"

        chat_page.send_message(test_message)

        # PPT 생성 완료 후 '생성 결과 받기' 버튼이 활성화될 때까지 대기
        chat_page.wait_for_ppt_result_button_ready()
        
        screenshot_path = chat_page.save_full_page_screenshot(
            "CH-011_ppt_respons.png"
        )
        logger.info(f"[CH-011] 전송한 메시지: {test_message}")
        logger.info(f"[CH-011] PPT 생성 결과 버튼 활성화 확인 완료")
        logger.info(f"[CH-011] 스크린샷 저장 완료, 수동 검증 대기중: {screenshot_path}")


    #[CH-012], [CH-013]-------------------------------------------------------------
    @allure.title("[CH-012],[CH-013] 검색 기능의 정확도 및 불러오기")
    def test_find_history_by_search_keyword(self, logged_in_driver):
        """
        [CH-015] 검색탭 상단에 “QA에 대해 30자 이내로 설명해줘“가 존재해야 한다.
        [CH-016] 검색탭에서 질문을 검색했을 때 “QA에 대해 30자 이내로 설명해줘“가 존재해야 한다.
        """

        chat_page = ChatPage(logged_in_driver)

        chat_page.send_message(QA_TEST_MESSAGE)

        chat_page.wait_for_ai_response()

        # 새 대화 클릭
        chat_page.click_new_chat_button()

        chat_page.click_search_button()

        # 검색 기록 내 입력칸에 "QA에 대해 30자 이내로 설명해줘" 입력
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


                logger.info(f"[CH-012], [CH-cd013] 검색어 입력 후 검색 결과 클릭 및 페이지 이동 확인 완료")

                break
        else:
            raise NoSuchElementException(
                logger.info(f"'{QA_TEST_MESSAGE}'가 포함된 검색 결과를 찾을 수 없습니다.")
            )
        logger.info("[CH-012/013] 검색 결과 클릭 및 대화 기록 불러오기 검증 완료")


    #[CH-014]-----------------------------------------------------------------------
    @allure.title("[CH-014] 채팅 바로가기")
    def test_find_history_by_clicking_sidebar_item(self, logged_in_driver):
        """
        [CH-014] 좌측 사이트탭에 대화 기록이 존재하고 클릭하면 이전에 했던 대화 내용과 일치한다.
        """

        chat_page = ChatPage(logged_in_driver)

        chat_page.send_message(QA_TEST_MESSAGE)

        chat_page.wait_for_ai_response()

        # 현재 대화 URL 저장
        before_new_chat_url = logged_in_driver.current_url

        # 새 대화 클릭
        chat_page.click_new_chat_button()

        # 새 대화 화면으로 이동했는지 확인
        chat_page.wait.until(
            lambda driver: driver.current_url != before_new_chat_url
        )

        # 좌측 사이드바 최신 대화 기록 클릭 + 해당 기록 URL 저장
        target_url = chat_page.click_first_sidebar_history_item()

        # 클릭한 기록 URL로 이동했는지 확인
        chat_page.wait.until(
            lambda driver: driver.current_url == target_url
        )

        current_url = logged_in_driver.current_url

        assert current_url == target_url, (
        f"좌측 사이드바 최신 대화 기록으로 이동하지 않았습니다. "
        f"현재 URL: {current_url}, 기대 URL: {target_url}"
        )
        # 이동한 화면에 이전 질문이 포함되어 있는지 확인
        page_text = logged_in_driver.find_element(By.TAG_NAME, "body").text

        assert QA_TEST_MESSAGE in page_text, (
            logger.info(f"불러온 대화 기록 화면에 이전 질문 '{QA_TEST_MESSAGE}' 문구가 없습니다.")
        )

        logger.info("[CH-014] 좌측 사이드바 최신 대화 기록 클릭 및 이전 질문 일치 검증 완료")