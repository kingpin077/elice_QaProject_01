"""
헬피챗 채팅 전송 및 AI 응답 기능에 대한 UI 시나리오 테스트 스크립트.
"""

import pytest
import allure
import logging
from pathlib import Path
from pages.chat_page import ChatPage
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.support import expected_conditions as EC

logger = logging.getLogger(__name__)

QA_TEST_MESSAGE = "QA에 대해 30자 이내로 설명해줘"

@pytest.fixture
def chat_page(logged_in_driver):
    """ChatPage 객체를 생성하고, 테스트 후 새로 생성된 대화 기록을 삭제합니다."""
    # Page Object 초기화 (로그인 픽스처 주입)
    page = ChatPage(logged_in_driver)

    logger.info("[CHAT][SETUP] ChatPage 초기화 완료")

    before_first_history_href = page.get_first_sidebar_history_href_or_none()

    logger.info(f"[CHAT][SETUP] 테스트 전 최신 대화 기록 URL: {before_first_history_href}")

    yield page

    try:
        is_deleted = page.delete_latest_chat_if_created(before_first_history_href)

        if is_deleted:
            logger.info("[CHAT][TEARDOWN] 테스트로 생성된 최신 대화 기록 삭제 완료")
        else:
            logger.info("[CHAT][TEARDOWN] 새로 생성된 대화 기록이 없어 삭제 생략")

    except Exception as e:
        logger.warning(f"[CHAT][TEARDOWN] 대화 기록 삭제 중 예외 발생: {e}")

@pytest.fixture
def send_chat_and_wait(chat_page):
    """메시지를 전송하고 AI 응답을 기다린 뒤 응답 텍스트를 반환합니다."""
    def _send(test_id, message):
        logger.info(f"[{test_id}] 메시지 전송 시작")
        logger.info(f"[{test_id}] 전송 메시지: {message}")

        before_response_count = chat_page.get_completed_ai_response_count()
        logger.info(f"[{test_id}] 전송 전 완료된 AI 응답 개수: {before_response_count}")

        # 테스트 액션(Test Action): 메시지 전송
        chat_page.send_message(message)

        logger.info(f"[{test_id}] 메시지 전송 완료, AI 응답 대기 시작")

        # 검증(Assertion): AI 응답 대기 및 확인
        response_text = chat_page.wait_for_new_ai_response(before_response_count)

        # 응답이 정상적으로 돌아왔는지 확인 (빈 문자열이 아님을 검증)
        assert response_text is not None, f"[{test_id}] AI 응답 요소를 찾을 수 없습니다."
        assert len(response_text.strip()) > 0, f"[{test_id}] AI 응답 텍스트가 비어있습니다."

        after_response_count = chat_page.get_completed_ai_response_count()
        logger.info(f"[{test_id}] 응답 후 완료된 AI 응답 개수: {after_response_count}")
        logger.info(f"[{test_id}] 새 AI 응답 수신 완료")
        logger.info(f"[{test_id}] AI 응답 내용: {response_text}")

        return response_text

    return _send

@pytest.fixture
def save_chat_screenshot(chat_page):
    """채팅 화면 스크린샷을 저장하고 경로를 반환합니다."""
    def _save(test_id, file_name):
        logger.info(f"[{test_id}] 스크린샷 저장 시작: {file_name}")

        screenshot_path = chat_page.save_full_page_screenshot(file_name, category="CH")

        logger.info(f"[{test_id}] 스크린샷 저장 완료, 수동 검증 대기중: {screenshot_path}")

        return screenshot_path

    return _save


@allure.feature("채팅 기능")
@allure.story("메시지 전송 및 응답")
class TestChat:
    """채팅 기능 검증 테스트 스위트"""

    #[CH-001]-----------------------------------------------------------------------
    @pytest.mark.smoke
    @allure.title("[CH-001] 일반 질문 응답")
    @allure.description("""[CH-001] 정상적으로 로그인한 사용자는 헬피챗에서 메시지를 전송하고 AI의 응답을 받을 수 있어야 한다.""")
    def test_send_chat_and_receive_response(self, send_chat_and_wait, save_chat_screenshot): # 'logged_in_driver'를 주입받기
        """[CH-001] 정상적으로 로그인한 사용자는 헬피챗에서 메시지를 전송하고 AI의 응답을 받을 수 있어야 한다."""
        
        test_id = "CH-001"

        logger.info(f"[{test_id}] 일반 질문 응답 테스트 시작")

        send_chat_and_wait(test_id, QA_TEST_MESSAGE)

        save_chat_screenshot(test_id, "CH-001_send_chat_and_receive_response.png")

        logger.info(f"[{test_id}] 일반 질문 응답 테스트 완료")
        

    #[CH-002]-----------------------------------------------------------------------
    @allure.title("[CH-002] 장문 질문 반응 테스트")
    @allure.description("""[CH-002] 장문 질문 입력 시에도 응답이 중간에 끊기지 않고, 질문의 의도에 맞는 답변을 받을 수 있어야 한다.""")
    def test_long_question_response(self, send_chat_and_wait, save_chat_screenshot):
        """[CH-002] 장문 질문 입력 시에도 응답이 중간에 끊기지 않고, 질문의 의도에 맞는 답변을 받을 수 있어야 한다."""
        
        test_id = "CH-002"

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

        logger.info(f"[{test_id}] 장문 질문 반응 테스트 시작")

        send_chat_and_wait(test_id, LONG_QUESTION)

        save_chat_screenshot(test_id, "CH-002_long_question_full_response.png")

        logger.info(f"[{test_id}] 장문 질문 반응 테스트 완료")

    
    #[CH-003]-----------------------------------------------------------------------
    @allure.title("[CH-003] 반복 질문 프롬프트 입력")
    @allure.description("""[CH-003] 반복 질문 입력 시에도 3번 모두 일관된 내용으로 정상 답변 받을 수 있어야 한다.""")
    def test_same_question_response(self, send_chat_and_wait, save_chat_screenshot):
        """[CH-003] 반복 질문 입력 시에도 3번 모두 일관된 내용으로 정상 답변 받을 수 있어야 한다."""
        
        test_id = "CH-003"

        logger.info(f"[{test_id}] 반복 질문 프롬프트 입력 테스트 시작")

        for i in range(3):
            step_id = f"{test_id}-{i + 1}"

            logger.info(f"[{step_id}] {i + 1}번째 반복 질문 시작")

            send_chat_and_wait(step_id, QA_TEST_MESSAGE)

            save_chat_screenshot(step_id, f"CH-003_same_question_response_{i + 1}.png")
            
            logger.info(f"[{step_id}] {i + 1}번째 반복 질문 검증 완료")

        logger.info(f"[{test_id}] 반복 질문 프롬프트 입력 테스트 완료")


    #[CH-004]-----------------------------------------------------------------------
    @allure.title("[CH-004] 문맥 유지 테스트")
    @allure.description("""[CH-004] 사용자가 이전 대화에서 제공한 정보를 이후 질문에서 기억하고 응답할 수 있어야 한다.""")
    def test_chat_context_memory_response(self, send_chat_and_wait, save_chat_screenshot):
        """[CH-004] 사용자가 이전 대화에서 제공한 정보를 이후 질문에서 기억하고 응답할 수 있어야 한다."""
        
        test_id = "CH-004"

        first_message = "나는 SW QA5기야"
        second_message = "내가 SW QA 몇 기야?"

        send_chat_and_wait(f"{test_id}-1차", first_message)

        save_chat_screenshot(f"{test_id}-1차", "CH-004_context_memory_first_message.png")

        send_chat_and_wait(f"{test_id}-2차", second_message)

        save_chat_screenshot(f"{test_id}-2차", "CH-004_context_memory_second_question_response.png")

        logger.info(f"[{test_id}] 문맥 유지 테스트 완료, 수동 검증 대기중")


    # [CH-005]-----------------------------------------------------------------------
    @allure.title("[CH-005] 코드 실행 가능 테스트")
    @allure.description("""[CH-005] 1부터 10까지 더하는 로직을 올바르게 코드로 생성되어야 한다.""")
    def test_code_generation_response(self, send_chat_and_wait, save_chat_screenshot):
        """[CH-005] 1부터 10까지 더하는 로직을 올바르게 코드로 생성되어야 한다."""

        test_id = "CH-005"
        test_message = "1부터 10까지 더하는 코드 생성해줘"

        logger.info(f"[{test_id}] 코드 실행 가능 테스트 시작")

        send_chat_and_wait(test_id, test_message)

        save_chat_screenshot(test_id, "CH-005_code_generation_response.png")

        logger.info(f"[{test_id}] 코드 실행 가능 테스트 완료")


    #[CH-006]-----------------------------------------------------------------------
    @allure.title("[CH-006] 코드 설명 테스트")
    @allure.description("""[CH-006] Python 코드 설명 올바르게 설명해야 한다.""")
    def test_code_explanation_response(self, send_chat_and_wait, save_chat_screenshot):
        """[CH-006] Python 코드 설명 올바르게 설명해야 한다."""

        test_id = "CH-006"
        test_message = "total = sum(range(1, 11)); print(total) 다음 Python 코드의 동작을 설명해줘."

        logger.info(f"[{test_id}] 코드 설명 테스트 시작")

        send_chat_and_wait(test_id, test_message)

        save_chat_screenshot(test_id, "CH-006_code_explanation_response.png")

        logger.info(f"[{test_id}] 코드 설명 테스트 완료")


    #[CH-007]-----------------------------------------------------------------------
    @allure.title("[CH-007] 파일 업로드 후 질의응답 테스트")
    @allure.description("""[CH-007] PDF 파일이 정상 업로드되고, 파일 기반 질문 전송 후 AI 응답이 생성되어야 한다.""")
    def test_file_upload(self, chat_page: ChatPage, send_chat_and_wait):
        """[CH-007] 채팅 화면에서 PDF 파일 업로드 후 파일 기반 질문이 정상 처리되어야 한다."""

        test_id = "CH-007"

        file_path = (
            Path(__file__).resolve().parents[2]
            / "test_upload_file"
            / "test_file.pdf"
        )

        file_name = "test_file.pdf"

        logger.info(f"[{test_id}] 업로드할 파일 경로: {file_path}")

        assert file_path.exists(), (f"[{test_id}] 업로드 테스트 파일을 찾을 수 없습니다: {file_path}")

        # 파일 업로드
        chat_page.upload_file(str(file_path))
        logger.info(f"[{test_id}] 파일 업로드 시도 완료 - 파일명: {file_name}")

        # 업로드된 파일명 노출 확인
        uploaded_file = chat_page.wait_for_uploaded_file_name(file_name)

        assert uploaded_file is not None, (f"[{test_id}] 업로드된 파일명이 화면에 노출되지 않았습니다. 파일명: {file_name}")

        logger.info(f"[{test_id}] 파일 업로드 확인 완료 - 파일명: {file_name}")

        # 파일 기반 질문 전송 + AI 응답 대기
        response_text = send_chat_and_wait(test_id, "업로드한 PDF 파일 내용을 간단히 요약해줘.")

        assert response_text is not None, (f"[{test_id}] 파일 업로드 후 AI 응답이 생성되지 않았습니다.")

        assert len(response_text.strip()) > 0, (f"[{test_id}] 파일 업로드 후 AI 응답 텍스트가 비어있습니다.")

        logger.info(f"[{test_id}] 파일 업로드 후 질의응답 확인 완료")


    #[CH-008], [CH-009]-----------------------------------------------------------------------
    @allure.title("[CH-008], [CH-009] 이미지 생성 및 수정 테스트")
    @allure.description("""
        [CH-008] 요청한 이미지가 올바르게 생성되어야 한다.
        [CH-009] 이전 이미지에서 요청한대로 수정되어야 한다.
        """)
    def test_image_response(self, chat_page, save_chat_screenshot):
        """
        [CH-008] 요청한 이미지가 올바르게 생성되어야 한다.
        [CH-009] 이전 이미지에서 요청한대로 수정되어야 한다.
        """
        
        first_test_id = "CH-008"
        second_test_id = "CH-009"

        first_message = "고양이 이미지 생성해줘."
        second_message = "머리 위에 빨간 리본을 추가해줘."

        logger.info(f"[{first_test_id}] 이미지 생성 및 수정 테스트 시작")

        chat_page.click_plus_button()
        logger.info(f"[{first_test_id}] 플러스 버튼 클릭 완료")

        chat_page.click_image_generation_menu()
        logger.info(f"[{first_test_id}] 이미지 생성 메뉴 클릭 완료")

        before_image_count = chat_page.get_generated_image_count()
        logger.info(f"[{first_test_id}] 이미지 생성 전 이미지 개수: {before_image_count}")

        chat_page.send_message(first_message)
        logger.info(f"[{first_test_id}] 전송한 메시지: {first_message}")

        chat_page.wait_for_generated_image_count_increased(before_image_count)
        logger.info(f"[{first_test_id}] 이미지 개수 증가 확인 완료")

        chat_page.wait_for_latest_generated_image_loaded()
        logger.info(f"[{first_test_id}] 최신 생성 이미지 로딩 완료")

        save_chat_screenshot(first_test_id, "CH-008_first_image_response.png")

        logger.info(f"[{second_test_id}] 이미지 수정 요청 시작")

        before_image_count = chat_page.get_generated_image_count()
        logger.info(f"[{second_test_id}] 이미지 수정 전 이미지 개수: {before_image_count}")

        chat_page.send_message(second_message)
        logger.info(f"[{second_test_id}] 전송한 메시지: {second_message}")

        chat_page.wait_for_generated_image_count_increased(before_image_count)
        logger.info(f"[{second_test_id}] 이미지 개수 증가 확인 완료")

        chat_page.wait_for_latest_generated_image_loaded()
        logger.info(f"[{second_test_id}] 최신 수정 이미지 로딩 완료")

        save_chat_screenshot(second_test_id, "CH-009_second_image_response.png")

        logger.info(f"[{first_test_id}], [{second_test_id}] 이미지 생성 및 수정 테스트 완료, 수동 검증 대기중")


    #[CH-010]-----------------------------------------------------------------------
    @allure.title("[CH-010] PPT 생성 및 결과 버튼 노출 테스트")
    @allure.description("""[CH-010] PPT 생성 요청 후 '생성 결과 받기' 버튼이 활성화되어 노출되어야 한다.""")
    def test_ppt_response(self, chat_page, save_chat_screenshot):
        """[CH-010] PPT 생성 후 결과 받기 버튼이 정상적으로 노출되는지 확인한다."""
       
        test_id = "CH-010"
        test_message = "QA를 설명하는 PPT 짧게 생성해줘"

        logger.info(f"[{test_id}] PPT 생성 및 결과 버튼 노출 테스트 시작")

        chat_page.click_plus_button()
        logger.info(f"[{test_id}] 플러스 버튼 클릭 완료")

        chat_page.click_ppt_generation_menu()
        logger.info(f"[{test_id}] PPT 생성 메뉴 클릭 완료")

        chat_page.send_message(test_message)
        logger.info(f"[{test_id}] 전송한 메시지: {test_message}")

        chat_page.wait_for_ppt_result_button_ready()
        logger.info(f"[{test_id}] PPT 생성 결과 버튼 활성화 확인 완료")

        save_chat_screenshot(test_id, "CH-010_ppt_response.png")

        logger.info(f"[{test_id}] PPT 생성 및 결과 버튼 노출 테스트 완료, 수동 검증 대기중")


    #[CH-011], [CH-012]-------------------------------------------------------------
    @allure.title("[CH-011],[CH-012] 검색 기능의 정확도 및 불러오기")
    @allure.description("""
        [CH-011] 검색탭 상단에 “QA에 대해 30자 이내로 설명해줘“가 존재해야 한다.
        [CH-012] 검색탭에서 질문을 검색했을 때 “QA에 대해 30자 이내로 설명해줘“가 존재해야 한다.
        """)
    def test_find_history_by_search_keyword(self, chat_page, send_chat_and_wait):
        """
        [CH-011] 검색탭 상단에 “QA에 대해 30자 이내로 설명해줘“가 존재해야 한다.
        [CH-012] 검색탭에서 질문을 검색했을 때 “QA에 대해 30자 이내로 설명해줘“가 존재해야 한다.
        """
        
        test_id = "CH-011/012"

        logger.info(f"[{test_id}] 검색 기능 정확도 및 불러오기 테스트 시작")

        send_chat_and_wait(test_id, QA_TEST_MESSAGE)

        before_new_chat_url = chat_page.driver.current_url
        logger.info(f"[{test_id}] 새 대화 클릭 전 URL: {before_new_chat_url}")

        chat_page.click_new_chat_button()
        logger.info(f"[{test_id}] 새 대화 버튼 클릭 완료")

        chat_page.wait.until(lambda driver: driver.current_url != before_new_chat_url)
        logger.info(f"[{test_id}] 새 대화 화면 이동 확인 완료")

        chat_page.click_search_button()
        logger.info(f"[{test_id}] 검색 버튼 클릭 완료")

        search_input = chat_page.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "input[placeholder='검색']")))

        search_input.clear()
        search_input.send_keys(QA_TEST_MESSAGE)

        logger.info(f"[{test_id}] 검색어 입력 완료: {QA_TEST_MESSAGE}")

        history_items = chat_page.wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div[role='dialog'] a[href*='/ai-helpy-chat/chats/']")))

        logger.info(f"[{test_id}] 검색 결과 개수: {len(history_items)}")

        for item in history_items:
            if QA_TEST_MESSAGE in item.text:
                target_url = item.get_attribute("href")

                logger.info(f"[{test_id}] 검색 결과 대상 URL 저장 완료: {target_url}")

                chat_page.driver.execute_script("arguments[0].click();", item)
                logger.info(f"[{test_id}] 검색 결과 클릭 완료")

                chat_page.wait.until(lambda driver: driver.current_url == target_url)

                current_url = chat_page.driver.current_url

                assert current_url == target_url, (
                    f"검색 결과 클릭 후 대화 상세 페이지로 이동하지 않았습니다. "
                    f"현재 URL: {current_url}, 기대 URL: {target_url}"
                )

                logger.info(f"[{test_id}] 검색 결과 클릭 후 대화 상세 페이지 이동 확인 완료")
                break

        else:
            raise NoSuchElementException(f"'{QA_TEST_MESSAGE}'가 포함된 검색 결과를 찾을 수 없습니다.")

        logger.info(f"[{test_id}] 검색 결과 클릭 및 대화 기록 불러오기 검증 완료")


    #[CH-013]-----------------------------------------------------------------------
    @allure.title("[CH-013] 채팅 바로가기")
    @allure.description("""[CH-013] 좌측 사이트탭에 대화 기록이 존재하고 클릭하면 이전에 했던 대화 내용과 일치한다.""")
    def test_find_history_by_clicking_sidebar_item(self, chat_page, send_chat_and_wait):
        """[CH-013] 좌측 사이트탭에 대화 기록이 존재하고 클릭하면 이전에 했던 대화 내용과 일치한다."""

        test_id = "CH-013"

        logger.info(f"[{test_id}] 채팅 바로가기 테스트 시작")

        send_chat_and_wait(test_id, QA_TEST_MESSAGE)

        before_new_chat_url = chat_page.driver.current_url
        logger.info(f"[{test_id}] 새 대화 클릭 전 URL: {before_new_chat_url}")

        chat_page.click_new_chat_button()
        logger.info(f"[{test_id}] 새 대화 버튼 클릭 완료")

        chat_page.wait.until(
            lambda driver: driver.current_url != before_new_chat_url
        )

        logger.info(f"[{test_id}] 새 대화 화면 이동 확인 완료")

        target_url = chat_page.click_first_sidebar_history_item()
        logger.info(f"[{test_id}] 좌측 사이드바 최신 대화 기록 클릭 완료")
        logger.info(f"[{test_id}] 클릭한 기록 URL: {target_url}")

        chat_page.wait.until(
            lambda driver: driver.current_url == target_url
        )

        current_url = chat_page.driver.current_url

        assert current_url == target_url, (
            f"좌측 사이드바 최신 대화 기록으로 이동하지 않았습니다. "
            f"현재 URL: {current_url}, 기대 URL: {target_url}"
        )

        logger.info(f"[{test_id}] 좌측 사이드바 기록 URL 이동 확인 완료")

        page_text = chat_page.driver.find_element(By.TAG_NAME, "body").text

        assert QA_TEST_MESSAGE in page_text, (
            f"불러온 대화 기록 화면에 이전 질문 '{QA_TEST_MESSAGE}' 문구가 없습니다."
        )

        logger.info(f"[{test_id}] 불러온 대화 기록 화면에서 이전 질문 문구 확인 완료")
        logger.info(f"[{test_id}] 채팅 바로가기 테스트 완료")