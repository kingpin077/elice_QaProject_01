"""
PPT 생성 기능에 대한 UI 시나리오 테스트 스크립트.
"""

import os
import pytest
import allure
import logging
from pages.tool_ppt_page import ToolPptPage

logger = logging.getLogger(__name__)


@pytest.fixture
def opened_ppt_page(logged_in_driver, base_url) -> ToolPptPage:
    """PPT 생성 도구 페이지까지 진입한 뒤 입력값과 옵션을 초기화한 상태를 반환합니다."""
    tool_ppt_page = ToolPptPage(logged_in_driver, base_url)

    tool_ppt_page.open()
    logger.info("PPT 생성 도구 페이지 진입 완료")

    tool_ppt_page.clear_ppt_form()
    logger.info("[SETUP] PPT 입력값 초기화 및 심층조사 모드 비활성화 완료")

    return tool_ppt_page


@allure.feature("도구 기능")
@allure.story("PPT 생성")
class TestPpt:
    """PPT 생성 기능 검증 테스트 스위트"""

#[CH-001]-----------------------------------------------------------------------

    @pytest.mark.smoke
    @pytest.mark.slow
    @allure.title("[TP-001] ppt 생성 테스트")
    @allure.description("""[TP-001] 주제, 지시사항, 슬라이드/섹션 수 입력, 심층조사 모드 활성화 후 PPT가 정상 생성됨 """)
    def test_create_ppt(self, opened_ppt_page: ToolPptPage):
        """[TP-001] 주제, 지시사항, 슬라이드/섹션 수 입력, 심층조사 모드 활성화 후 PPT가 정상 생성됨 """
        
        # 주제 입력
        opened_ppt_page.enter_ppt_topic("QA란?")

        # 지시사항 입력
        opened_ppt_page.enter_ppt_instruction("초보자도 이해하기 쉽게 설명")

        logger.info("[TP-001] PPT 주제 및 지시사항 입력 완료")

        # 슬라이드 수 입력
        opened_ppt_page.enter_slides_count(3)

        # 섹션 수 입력
        opened_ppt_page.enter_section_count(2)

        logger.info("[TP-001] PPT 슬라이드 수/섹션 수 입력 완료")

        # 심층조사 모드 클릭
        opened_ppt_page.turn_on_deep_research_mode()
        logger.info("[TP-001] 심층조사 모드 활성화 완료")

        # 생성 전 기존 다운로드 링크 저장
        before_href = opened_ppt_page.get_result_download_href()
        
        # 생성 버튼 클릭
        opened_ppt_page.click_generate_button()
        logger.info("[TP-001] PPT 생성 버튼 클릭 완료")
        
        # 결과 다시 생성하기 팝업 다시 생성 버튼 클릭
        is_confirm_clicked = opened_ppt_page.click_confirm_button_if_visible()

        if is_confirm_clicked:
            logger.info("[TP-001] 결과 다시 생성 확인 버튼 클릭 완료")
        else:
            logger.info("[TP-001] 결과 다시 생성 확인 창 미노출")

        # PPT 생성 결과 다운로드 버튼 대기
        result_button = opened_ppt_page.wait_for_new_result_button(before_href)

        assert result_button is not None, "PPT 생성 결과 다운로드 버튼이 노출되지 않았습니다."
        assert result_button.get_attribute("href"), "PPT 다운로드 링크가 존재하지 않습니다."
        assert result_button.get_attribute("href") != before_href, ("이전 PPT 다운로드 링크와 동일합니다. 새 결과가 생성되지 않았을 수 있습니다.")

        logger.info("[TP-001] PPT 생성 결과 다운로드 버튼 확인 완료")

        # 다운로드 저장 폴더 설정
        download_dir = os.path.abspath(os.path.join("test_results_file", "test_ppt_file"))

        opened_ppt_page.set_download_directory(download_dir)

        # 다운로드 전 기존 PPT 파일 목록 저장
        before_files = set(os.listdir(download_dir))

        # 생성 결과 다운받기
        opened_ppt_page.click_result_button()
        logger.info("[TP-001] PPT 생성 결과 다운로드 버튼 클릭 완료")

        # 다운로드된 PPT 파일 검증
        file_name = opened_ppt_page.verify_ppt_file_downloaded(
            download_dir,
            before_files
        )

        assert file_name, "[TP-001] 다운로드된 PPT 파일명이 비어 있습니다."

        logger.info(f"[TP-001] PPT 생성 결과 다운로드 완료, 파일명: {file_name}")
        logger.info(f"[TP-001] PPT 파일 저장 경로: {os.path.join(download_dir, file_name)}")
        logger.info("[TP-001] 저장된 PPT 파일은 수동으로 열어 검증합니다.")


#[CH-002], [CH-003]-------------------------------------------------------------

    @allure.title("[TP-002],[TP-003] 주제 입력 제한 테스트")
    @allure.description("""
        [TP-002] PPT 주제 입력값이 1자 미만 또는 500자를 초과할 경우 제한 메시지가 노출되고 생성 버튼이 활성화되지 않아야 한다.
        [TP-003] PPT 주제 입력값이 공백만 있는 경우 제한 메시지가 노출되고 생성 버튼이 활성화되지 않아야 한다.
        """)
    @pytest.mark.parametrize(
        "case_name, topic",
        [
            ("0자 입력", ""),
            ("501자 입력", "가" * 501),
            ("공백만 입력", "     ")
        ]
    )

    def test_ppt_topic_input_limit(self, opened_ppt_page: ToolPptPage, case_name, topic):
        """
        [TP-002] PPT 주제 입력값이 1자 미만 또는 500자를 초과할 경우 제한 메시지가 노출되고 생성 버튼이 활성화되지 않아야 한다.
        [TP-003] PPT 주제 입력값이 공백만 있는 경우 제한 메시지가 노출되고 생성 버튼이 활성화되지 않아야 한다.
        """

        expected_message = "1자 이상 500자 이하로 입력해주세요."

        if case_name == "공백만 입력":
            test_id = "TP-003"
        else:
            test_id = "TP-002"

        logger.info(f"[{test_id}] 주제 입력 제한 테스트 시작 - {case_name}")

        # 제한값 입력
        opened_ppt_page.enter_ppt_topic(topic)

        logger.info(f"[{test_id}] 주제 입력 완료 - {case_name}, 입력 길이: {len(topic)}")

        # 제한 메시지 확인
        actual_message = opened_ppt_page.get_limit_message_or_none(expected_message)

        assert actual_message is not None, (
            f"[{test_id}][{case_name}] 주제 입력 제한 메시지가 노출되지 않았습니다. "
            f"입력값 길이: {len(topic)}, 기대 메시지: {expected_message}"
        )

        assert expected_message in actual_message, (
            f"[{test_id}][{case_name}] 주제 입력 제한 메시지가 올바르지 않습니다. "
            f"기대 메시지: {expected_message}, 실제 메시지: {actual_message}"
        )

        logger.info(f"[{test_id}] 주제 입력 제한 메시지 확인 완료 - {case_name}")

        # 생성 버튼 비활성화 확인
        assert not opened_ppt_page.is_generate_button_enabled(), (f"[{test_id}][{case_name}] 유효하지 않은 주제 입력값인데 생성 버튼이 활성화되어 있습니다.")

        logger.info(f"[{test_id}] 생성 버튼 비활성화 확인 완료 - {case_name}")


#[TP-004]-----------------------------------------------------------------------

    @allure.title("[TP-004] 슬라이드 수/섹션 수 문자·숫자 혼합 입력 제한 테스트")
    @allure.description("""[TP-004] 슬라이드 수와 섹션 수 입력칸에 문자와 숫자가 혼합된 값 입력 시, 입력값이 그대로 반영되지 않아야 한다.""")
    @pytest.mark.parametrize(
        "case_name, enter_method_name, get_value_method_name",
        [
            ("슬라이드 수 문자·숫자 혼합 입력", "enter_slides_count", "get_slides_count_value"),
            ("섹션 수 문자·숫자 혼합 입력", "enter_section_count", "get_section_count_value"),
        ]
    )
    def test_ppt_number_field_text_input_limit(self, opened_ppt_page: ToolPptPage, case_name, enter_method_name, get_value_method_name):
        """[TP-004] 슬라이드 수와 섹션 수 입력칸에 문자와 숫자가 혼합된 값 입력 시, 입력값이 그대로 반영되지 않아야 한다."""
        
        text_value = "abc0"

        logger.info(f"[TP-004] 문자 포함 입력 제한 테스트 시작 - {case_name}")

        enter_method = getattr(opened_ppt_page, enter_method_name)
        get_value_method = getattr(opened_ppt_page, get_value_method_name)

        enter_method(text_value)

        actual_value = get_value_method()

        logger.info(
            f"[TP-004] 문자 포함 입력 시도 완료 - {case_name}, "
            f"입력값: {text_value}, 실제 반영값: {actual_value}"
        )

        assert text_value not in actual_value, (
            f"[{case_name}] 문자와 숫자가 혼합된 입력값이 그대로 반영되었습니다. "
            f"입력 시도값: {text_value}, 실제 반영값: {actual_value}"
        )

        logger.info(f"[TP-004] 숫자 입력칸 문자 포함 입력 미반영 확인 완료 - {case_name}")


#[TP-005]-----------------------------------------------------------------------

    @allure.title("[TP-005] 슬라이드 수 입력 제한 테스트")
    @allure.description("""[TP-005] PPT 슬라이드 수가 3 미만 또는 50 초과일 경우 제한 메시지가 노출되어야 한다.""")
    @pytest.mark.parametrize(
        "case_name, slides_count",
        [
            ("최소값 미만", 2),
            ("최대값 초과", 51),
        ]
    )
    def test_ppt_slides_count_input_limit(self, opened_ppt_page: ToolPptPage, case_name, slides_count):
        """[TP-005] PPT 슬라이드 수가 3 미만 또는 50 초과일 경우 제한 메시지가 노출되어야 한다."""
        
        expected_message = "3 이상 50 이하로 입력해주세요."

        logger.info(f"[TP-005] 슬라이드 수 입력 제한 테스트 시작 - {case_name}")

        opened_ppt_page.enter_slides_count(slides_count)

        logger.info(f"[TP-005] 슬라이드 수 입력 완료 - {case_name}, 입력값: {slides_count}")

        actual_message = opened_ppt_page.get_limit_message_or_none(expected_message)

        assert actual_message is not None, (
            f"[{case_name}] 슬라이드 수 입력 제한 메시지가 노출되지 않았습니다. "
            f"입력값: {slides_count}, 기대 메시지: {expected_message}"
        )

        assert expected_message in actual_message, (
            f"[{case_name}] 슬라이드 수 입력 제한 메시지가 올바르지 않습니다. "
            f"기대 메시지: {expected_message}, 실제 메시지: {actual_message}"
        )

        logger.info(f"[TP-005] 슬라이드 수 입력 제한 메시지 확인 완료 - {case_name}")

# [TP-006]-----------------------------------------------------------------------

    @allure.title("[TP-006] 섹션 수 최대값 초과 입력 제한 테스트")
    @allure.description("""[TP-006] PPT 섹션 수가 최대 허용값인 8을 초과할 경우 제한 메시지가 노출되어야 한다.""")
    def test_ppt_section_count_max_limit(self, opened_ppt_page: ToolPptPage):
        """[TP-006] PPT 섹션 수가 최대 허용값인 8을 초과할 경우 제한 메시지가 노출되어야 한다."""
        
        case_name = "최대값 초과"
        section_count = 9
        expected_message = "1 이상 8 이하로 입력해주세요."

        logger.info(f"[TP-006] 섹션 수 입력 제한 테스트 시작 - {case_name}")

        opened_ppt_page.enter_section_count(section_count)

        logger.info(f"[TP-006] 섹션 수 입력 완료 - {case_name}, 입력값: {section_count}")

        actual_message = opened_ppt_page.get_limit_message_or_none(expected_message)

        assert actual_message is not None, (
            f"[{case_name}] 섹션 수 입력 제한 메시지가 노출되지 않았습니다. "
            f"입력값: {section_count}, 기대 메시지: {expected_message}"
        )

        assert expected_message in actual_message, (
            f"[{case_name}] 섹션 수 입력 제한 메시지가 올바르지 않습니다. "
            f"기대 메시지: {expected_message}, 실제 메시지: {actual_message}"
        )

        logger.info(f"[TP-006] 섹션 수 입력 제한 메시지 확인 완료 - {case_name}")

#[TP-007]-----------------------------------------------------------------------
    
    @allure.title("[TP-007] ppt 생성 중단 테스트")
    @allure.description("""[TP-007] ppt 생성 버튼 클릭 후 오른쪽 상단 중단 버튼 클릭 시 작업이 중단되어야 한다.""")
    def test_stop_ppt(self, opened_ppt_page: ToolPptPage):
        """[TP-007] ppt 생성 버튼 클릭 후 오른쪽 상단 중단 버튼 클릭 시 작업이 중단되어야 한다."""
        # 주제 입력
        opened_ppt_page.enter_ppt_topic("QA란?")

        logger.info("[TP-007] PPT 주제 입력 완료")

        # 생성 전 기존 다운로드 링크 저장
        before_href = opened_ppt_page.get_result_download_href()
        
        # 생성 버튼 클릭
        opened_ppt_page.click_generate_button()

        logger.info("[TP-007] PPT 생성 버튼 클릭 완료")
        
        # 결과 다시 생성하기 팝업 다시 생성 버튼 클릭
        is_confirm_clicked = opened_ppt_page.click_confirm_button_if_visible()

        if is_confirm_clicked:
            logger.info("[TP-007] 결과 다시 생성 확인 버튼 클릭 완료")
        else:
            logger.info("[TP-007] 결과 다시 생성 확인 창 미노출")

        # 생성 중단 버튼 클릭
        opened_ppt_page.click_stop_generation_button()

        logger.info("[TP-007] PPT 생성 중단 버튼 클릭 완료")
            
        # 중단 메시지 확인
        stopped_message = opened_ppt_page.wait_for_stopped_message()

        assert stopped_message == "요청에 의해 답변 생성을 중지했습니다.", (f"PPT 생성 중단 메시지가 올바르지 않습니다. 실제 메시지: {stopped_message}")

        logger.info("[TP-007] PPT 생성 중단 메시지 확인 완료")

        # 중단 후 새 다운로드 링크가 생성되지 않았는지 확인
        after_href = opened_ppt_page.get_result_download_href()

        assert after_href == before_href, ("PPT 생성을 중단했는데 새 다운로드 링크가 생성되었습니다. " f"생성 전 링크: {before_href}, 중단 후 링크: {after_href}")

        logger.info("[TP-007] PPT 생성 중단 후 새 다운로드 링크 미생성 확인 완료")

#[TP-008]-----------------------------------------------------------------------
    @allure.title("[TP-008] 돌아가기 경로 클릭")
    @allure.description("""[TP-008] 도구 목록 페이지로 정상 이동되어야 한다.""")
    def test_click_tool_list_breadcrumb(self, opened_ppt_page: ToolPptPage):
        """[TP-008] 도구 목록 페이지로 정상 이동되어야 한다."""

        # 도구 목록으로 이동
        opened_ppt_page.click_tool_list_breadcrumb()
        logger.info("[TP-008] 도구 목록 클릭 완료")

        assert "/ai-helpy-chat/tools" in opened_ppt_page.driver.current_url, ("도구 목록 페이지로 이동하지 않았습니다.")

        logger.info("[TP-008] 도구 목록 페이지 이동 완료")
