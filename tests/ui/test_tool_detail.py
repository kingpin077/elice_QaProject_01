# -*- coding: utf-8 -*-
"""
도구 - 세부 특기사항 UI 테스트 (TD-001~)

역할 분리:
  - test_tool_detail.py : 시나리오 실행 + assert 검증
  - tool_detail_page.py : 실제 UI 클릭·입력·조회
"""

import logging

import pytest

from pages.tool_detail_page import ToolDetailPage
from pages.tool_page import ToolPage

logger = logging.getLogger(__name__)


class TestToolDetail:
    """
    TD-001~: 세부 특기사항 도구 기능 테스트

    각 테스트마다 conftest logged_in_driver로 새 브라우저 + 로그인 상태에서 시작
    """

    TD_002_CASES = [
        {"학교급": "초등학교", "학년": "1학년", "과목": "국어", "단원": "1"},
        {"학교급": "중학교", "학년": "2학년", "과목": "영어", "단원": "2"},
        {"학교급": "고등학교", "학년": "3학년", "과목": "체육", "단원": "3"},
    ]

    @pytest.fixture(autouse=True)
    def setup(self, logged_in_driver, base_url):
        """로그인 → 도구 목록 → 세부 특기사항 페이지 진입 (공통 사전조건)"""
        self.driver = logged_in_driver
        self.base_url = base_url
        self.tool_page = ToolPage(logged_in_driver, base_url)
        self.detail_page = ToolDetailPage(logged_in_driver, base_url)

        self.tool_page.open()
        assert self.tool_page.is_tools_page_loaded() is True, (
            "도구 목록 페이지 로드 실패"
        )
        logger.info("도구 목록 페이지 진입 확인")

        self.tool_page.click_tool_by_index(ToolDetailPage.TOOL_INDEX)
        self.detail_page.wait_for_page_loaded()
        logger.info("세부 특기사항 도구 페이지 진입 확인")

    def test_TD_001(self):
        """
        TD-001: 돌아가기 테스트

        검증 로직:
          (setup) 도구 목록 → 세부 특기사항 페이지 진입
          1. [도구 목록] 버튼 클릭
          2. URL이 https://qaproject.elice.io/ai-helpy-chat/tools 인지 assert
        """
        self.detail_page.click_tools_list_link()
        logger.info("[도구 목록] 링크 클릭")

        current_url = self.detail_page.wait_for_tools_list_url()
        expected_url = self.detail_page.tools_list_url
        assert current_url.rstrip("/") == expected_url.rstrip("/"), (
            f"도구 목록 URL 불일치. 기대: {expected_url}, 실제: {current_url}"
        )
        assert self.tool_page.is_tools_page_loaded() is True, (
            "[도구 목록] 클릭 후 도구 목록 페이지로 이동하지 못했습니다."
        )

        logger.info(f"이동된 URL: {current_url}")
        logger.info("TD-001 돌아가기 테스트 성공")

    def test_TD_002(self):
        """
        TD-002: 수업 정보 입력 후 학생 정보 탭 표시값 검증

        검증 로직:
          세부 특기사항 페이지 진입
          1. 수업 정보 입력 탭 활성화
          2. 1~3차: 수업 정보 입력 → submit_class_info_and_go_to_student_tab()
             (최초 입력: 팝업 없이 이동 / 수정: [수정하기] 팝업 클릭 후 이동)
          3. 학생 정보 탭 표시값(학교급/학년/과목/단원) 확인
        """
        self.detail_page.ensure_class_info_tab()
        logger.info("수업 정보 입력 탭 활성화 및 폼 로드 확인")

        for index, case in enumerate(self.TD_002_CASES, start=1):
            if index > 1:
                self.detail_page.open_class_info_tab_for_edit()
                logger.info(f"[{index}차] 수업 정보 입력 탭으로 이동")

            self.detail_page.fill_class_info(
                case["학교급"], case["학년"], case["과목"], case["단원"]
            )
            logger.info(
                f"[{index}차] 수업 정보 입력: "
                f"{case['학교급']} / {case['학년']} / {case['과목']} / {case['단원']}"
            )

            modify_clicked = self.detail_page.submit_class_info_and_go_to_student_tab()
            if modify_clicked:
                logger.info(f"[{index}차] [다음으로] → [수정하기] 팝업 클릭 → 학생 정보 탭 이동")
            else:
                logger.info(f"[{index}차] [다음으로] → 팝업 없음 → 학생 정보 탭 이동")

            displayed = self.detail_page.get_displayed_class_info()
            for label, expected_value in case.items():
                assert displayed.get(label) == expected_value, (
                    f"[{index}차] {label} 표시 불일치. "
                    f"기대: {expected_value}, 실제: {displayed.get(label)}, 전체: {displayed}"
                )
                logger.info(f"[{index}차] {label} 표시 확인: {expected_value}")

        logger.info("TD-002 수업 정보 입력 및 표시값 검증 테스트 성공")
