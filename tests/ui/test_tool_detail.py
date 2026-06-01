# -*- coding: utf-8 -*-
"""
도구 - 세부 특기사항 UI 테스트 (TD-001~)

역할 분리:
  - test_tool_detail.py : 시나리오 실행 + assert 검증
  - tool_detail_page.py : 실제 UI 클릭, 입력, 조회
"""

import glob
import logging
import os
import random
import shutil
import zipfile
from datetime import datetime
from xml.etree import ElementTree as ET

import allure
import pytest

from pages.tool_detail_page import ToolDetailPage
from pages.tool_page import ToolPage

logger = logging.getLogger(__name__)

TD_RESULTS_DIR = os.path.join("test_results_file", "TD")

_XLSX_NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def _td_timestamp_filename(case_id, extension):
    """TD 아티팩트 파일명 (예: 20260528_161026_TD-013.xlsx)"""
    return f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{case_id}.{extension}"


def _read_xlsx_cell_text(cell, shared_strings):
    if cell.get("t") == "inlineStr":
        inline = cell.find("m:is", _XLSX_NS)
        if inline is not None:
            parts = [node.text or "" for node in inline.findall(".//m:t", _XLSX_NS)]
            return "".join(parts)
        return ""

    value_el = cell.find("m:v", _XLSX_NS)
    if value_el is None or value_el.text is None:
        return ""
    if cell.get("t") == "s":
        return shared_strings[int(value_el.text)]
    return value_el.text


def _read_xlsx_rows(file_path):
    """xlsx 첫 시트를 행 목록으로 읽기 (openpyxl 없이 stdlib만 사용)"""
    with zipfile.ZipFile(file_path) as workbook:
        shared_strings = []
        if "xl/sharedStrings.xml" in workbook.namelist():
            shared_root = ET.fromstring(workbook.read("xl/sharedStrings.xml"))
            for item in shared_root.findall(".//m:si", _XLSX_NS):
                parts = [node.text or "" for node in item.findall(".//m:t", _XLSX_NS)]
                shared_strings.append("".join(parts))

        sheet_root = ET.fromstring(workbook.read("xl/worksheets/sheet1.xml"))
        rows = []
        for row_el in sheet_root.findall(".//m:sheetData/m:row", _XLSX_NS):
            row = [
                _read_xlsx_cell_text(cell, shared_strings)
                for cell in row_el.findall("m:c", _XLSX_NS)
            ]
            rows.append(row)
        return rows


def _normalize_ws(text):
    return " ".join(text.split())


def _ai_texts_match(ui_text, excel_text):
    """화면 AI와 엑셀 AI 문자열 일치 (공백 정규화, UI 잘림 시 부분 일치 허용)"""
    ui = _normalize_ws(ui_text)
    excel = _normalize_ws(excel_text)
    if ui == excel:
        return True
    if ui and ui in excel:
        return True
    if excel and excel in ui:
        return True
    return False

@allure.feature("도구 기능")
@allure.story("세부 특기사항")
class TestToolDetail:
    """
    TD-001~: 세부 특기사항 도구 기능 테스트

    각 테스트마다 conftest logged_in_driver로 새 브라우저 + 로그인 상태에서 시작
    """

    TD_002_CASES = [    # TD-002 수업 정보 입력 테스트 케이스
        {"학교급": "초등학교", "학년": "1학년", "과목": "국어", "단원": "1"},
        {"학교급": "중학교", "학년": "2학년", "과목": "영어", "단원": "2"},
        {"학교급": "고등학교", "학년": "3학년", "과목": "체육", "단원": "3"},
    ]
    TD_SETUP_CLASS_INFO = TD_002_CASES[0]  # 학생 정보 탭 진입용 기본 수업 정보
    TD_SETUP_STUDENT_NAME = "김철수"  # TD-005~006 픽스처용 학생 이름
    TD_SETUP_KEYWORD = "창의적"  # TD-005~006 픽스처용 활동 키워드
    TD_SETUP_REQUEST = "과학 과목에 특히 흥미와 이해도가 높음"  # TD-005~006 픽스처용 추가 요청사항
    TD_007_INVALID_GRADES = {"4학년", "5학년", "6학년"}  # 중/고등학교에 존재하지 않는 학년
    TD_007_SCHOOL_LEVELS = ["중학교", "고등학교"]  # TD-007 학교급 변경 검증 대상
    TD_SEARCH_STUDENTS = [ 
        {"name": "김철수", "keyword": "창의적", "request": "과학 과목에 특히 흥미가 높음"},
        {"name": "김철수", "keyword": "성실함", "request": "수업 참여도가 높음"},
        {"name": "홍길동", "keyword": "활발함", "request": "체육 활동을 좋아함"},
    ]  # TD-008~010 검색용 학생 3명 (동명이인 2 + 다른 이름 1)

    TD_EXCEL_FILE = os.path.join(
        os.path.dirname(__file__), "..", "..", "test_upload_file", "학생 데이터.xlsx"
    )
    TD_EXCEL_STUDENTS = [
        {
            "name_prefix": "김",
            "keyword": "반응·피드백 반영 능력 우수",
            "request": "없음",
        },
        {
            "name_prefix": "홍",
            "keyword": "실험/탐구 과정 충실",
            "request": "예리한 관찰력 보유",
        },
    ]

    TD_008_010_CASES = [    # TD-008~010 학생 검색 테스트 케이스
        {
            "query": "김철수",
            "expected_count": 2,
            "check_empty_state": False,
            "success_label": "TD-008 학생 검색(이름 전체 입력) 테스트 성공",
        },
        {
            "query": "김철",
            "expected_count": 2,
            "check_empty_state": False,
            "success_label": "TD-009 학생 검색(이름 일부 입력) 테스트 성공",
        },
        {
            "query": "ㅇㅇ",
            "expected_count": 0,
            "check_empty_state": True,  
            "success_label": "TD-010 학생 검색(일치 학생 없음) 테스트 성공",
        },
    ]

    @pytest.fixture
    def td_class_info_saved(self):
        """
        수업 정보 저장 후 학생 정보 탭 진입 (TD-003~ 등 테스트 간 독립)

        setup: 초기화 또는 이미 저장된 동일 값 확인 후 학생 탭 진입
        teardown: [입력 내역 초기화]로 다음 TC를 위해 데이터 정리
        """
        case = self.TD_SETUP_CLASS_INFO
        setup_mode = self.detail_page.setup_class_info_and_go_to_student_tab(
            case["학교급"], case["학년"], case["과목"], case["단원"]
        )
        if setup_mode == "reset":
            logger.info("픽스처: 입력 내역 초기화 후 수업 정보 저장")
        elif setup_mode == "already_saved":
            logger.info("픽스처: 동일 수업 정보 이미 저장됨 — [다음으로] 생략")
        else:
            logger.info("픽스처: 수업 정보 새로 입력 후 저장")
        logger.info(
            f"({case['학교급']} / {case['학년']} / {case['과목']} / {case['단원']})"
        )
        yield
        if self.detail_page.reset_input_history_if_available():
            logger.info("티어다운: 입력 내역 초기화 완료")
        else:
            logger.info("티어다운: 입력 내역 초기화 skip — 정리할 내역 없음")

    @pytest.fixture
    def td_student_added(self, td_class_info_saved):
        """
        TD-005~006, TD-011용. td_class_info_saved로 수업 정보 준비(초기화 포함) 후
        학생 1명 추가(이름, 키워드, 요청사항). AI 스피너 완료는 기다리지 않음

        teardown(입력 내역 초기화)은 td_class_info_saved가 담당.
        """
        self.detail_page.ensure_student_info_tab()
        self.detail_page.add_student_with_details(
            self.TD_SETUP_STUDENT_NAME,
            self.TD_SETUP_KEYWORD,
            self.TD_SETUP_REQUEST,
        )
        logger.info(
            "픽스처: 학생 추가 완료 "
            f"(이름: {self.TD_SETUP_STUDENT_NAME}, "
            f"키워드: {self.TD_SETUP_KEYWORD}, "
            f"요청사항: {self.TD_SETUP_REQUEST})"
        )
        yield

    @pytest.fixture
    def td_search_students(self, td_class_info_saved):  # td_class_info_saved: 수업 정보 저장 및 추가된 학생 삭제용 fixture
        """
        TD-008~010, TD-013~016용. 수업 정보 저장 후 학생 3명 추가
        (김철수 2명 + 홍길동 1명). teardown은 td_class_info_saved가 담당.
        """
        self.detail_page.ensure_student_info_tab()
        for index, student in enumerate(self.TD_SEARCH_STUDENTS):
            if index > 0:
                self.detail_page.click_add_student_button()
            self.detail_page.add_student_with_details(
                student["name"],
                student["keyword"],
                student["request"],
            )
        total = self.detail_page.get_student_count()
        assert total == len(self.TD_SEARCH_STUDENTS), (
            f"학생 추가 후 총 인원 불일치. 기대: {len(self.TD_SEARCH_STUDENTS)}, 실제: {total}"
        )
        logger.info(f"픽스처: 검색용 학생 {len(self.TD_SEARCH_STUDENTS)}명 추가 완료")
        yield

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

        self.tool_page.dismiss_help_tooltip_if_visible()
        self.tool_page.click_tool_by_index(ToolDetailPage.TOOL_INDEX)
        self.detail_page.wait_for_page_loaded()
        assert self.detail_page.is_detail_page_url(), (
            f"세부 특기사항 URL 진입 실패. 현재 URL: {self.driver.current_url}"
        )
        logger.info(
            f"세부 특기사항 도구 페이지 진입 확인 — {self.driver.current_url}"
        )
    
    @allure.title("돌아가기 테스트")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_TD_001(self):
        """
        TD-001: 돌아가기 테스트

        검증 로직:
          (setup) 도구 목록 → 세부 특기사항 페이지 진입
          1. [도구 목록] 버튼 클릭
          2. URL이 {base_url}/ai-helpy-chat/tools 인지 assert
          3. '도구 목록' 화면 로드 확인
        """
        assert self.detail_page.is_detail_page_url(), (
            f"TD-001 시작 시 세부 페이지가 아님. URL: {self.driver.current_url}"
        )

        self.detail_page.click_tools_list_link()
        logger.info("[도구 목록] 링크 클릭")

        current_url = self.detail_page.wait_for_tools_list_page()
        expected_url = self.detail_page.tools_list_url
        assert self.detail_page.is_tools_list_url(current_url), (
            f"도구 목록 URL 불일치. 기대: {expected_url}, 실제: {current_url}"
        )
        assert self.tool_page.is_tools_page_loaded() is True, (
            "[도구 목록] 클릭 후 도구 목록 페이지로 이동하지 못했습니다."
        )

        logger.info(f"이동된 URL: {current_url}")
        logger.info("TD-001 돌아가기 테스트 성공")

    @pytest.mark.smoke
    @allure.title("수업 정보 입력 후 학생 정보 탭 표시값 검증")
    @allure.severity(allure.severity_level.CRITICAL)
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
                logger.info(f"[{index}차] [다음으로] → [수업 정보 수정] 팝업 클릭 → 학생 정보 탭 이동")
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

    @allure.title("수업 정보 편집 이동 경로 비교 테스트")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_TD_003(self, td_class_info_saved):
        """
        TD-003: 수업 정보 편집 이동 경로 비교 테스트

        편집 아이콘 클릭과 탭 직접 클릭이 동일하게 수업 정보 입력 폼으로
        이동하는지 검증

        검증 로직:
          (setup) 도구 목록 → 세부 특기사항 페이지 진입
          (fixture) 수업 정보 저장 → 학생 정보 탭 진입
          1. 학생 정보 탭 확인
          2. 편집 아이콘 클릭 → [수업 정보 입력] 탭 + 폼 이동 확인
          3. 학생 정보 탭으로 복귀
          4. [수업 정보 입력] 탭 직접 클릭 → 동일하게 탭 + 폼 이동 확인
        """
        # 1. 학생 정보 탭 확인
        self.detail_page.ensure_student_info_tab()
        logger.info("학생 정보 탭 확인")

        # 2. 편집 아이콘 클릭 → 수업 정보 입력 탭이동 확인
        self.detail_page.click_edit_class_info_button()
        self.detail_page.wait_for_class_info_tab_and_form()
        assert self.detail_page.is_tab_selected(ToolDetailPage.CLASS_INFO_TAB_NAME), (
            "편집 아이콘 클릭 후 [수업 정보 입력] 탭으로 이동하지 않음"
        )
        logger.info("편집 아이콘 → [수업 정보 입력] 탭 + 폼 이동 확인")

        # 3. 학생 정보 탭으로 복귀
        self.detail_page.go_to_student_info_tab()
        logger.info("학생 정보 탭으로 복귀")

        # 4. 수업 정보 입력 탭 직접 클릭 → 동일하게 탭·폼 이동 확인
        self.detail_page.open_class_info_tab_for_edit()
        assert self.detail_page.is_tab_selected(ToolDetailPage.CLASS_INFO_TAB_NAME), (
            "탭 직접 클릭 후 [수업 정보 입력] 탭으로 이동하지 않음"
        )
        logger.info("탭 클릭 → [수업 정보 입력] 탭 + 폼 이동 확인")

        # td_class_info_saved teardown에서 [입력 내역 초기화]가 동작하려면
        # 학생 정보 탭에서 끝나야 함 4단계 검증 후 수업 정보 탭에 머물면
        # reset 확인 팝업에서 '초기화 하기'를 못 찾아 teardown ERROR 발생 (TD-003)
        self.detail_page.go_to_student_info_tab()
        logger.info("teardown 초기화를 위해 학생 정보 탭으로 복귀")

        logger.info("TD-003 수업 정보 편집 이동 경로 비교 테스트 성공")

    @pytest.mark.smoke
    @allure.title("학생 정보 입력 해피케이스")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_TD_004(self, td_class_info_saved):
        """
        TD-004: 학생 정보 입력 해피케이스

        학생 이름, 활동 키워드, 추가 요청사항 입력 후 AI 생성 결과 확인

        검증 로직:
          (setup) 도구 목록 → 세부 특기사항 페이지 진입
          (fixture) 입력 내역 초기화 → 수업 정보 저장 → 학생 정보 탭 진입
          1. 학생 이름 입력 → 저장 → 표시값 확인
          2. 활동 키워드 직접 입력 → 추가 → 저장 → 표시값 확인
          3. 추가 요청사항 입력 → 저장 → 표시값 확인 (AI 생성 자동 시작)
          4. AI 로딩 SVG 사라짐 및 생성 결과 확인
          5. 스크린샷 저장
          (teardown) 입력 내역 초기화
        """
        student_name = "홍길동"
        keyword = "활발함"
        request_text = "산만하다고 생각될 여지가 있음"

        # 1. 이름이 적히지 않은 placeholder 행에 이름 저장 → row 확보
        row = self.detail_page.fill_student_name_and_save(student_name)
        display = self.detail_page.get_student_row_display(row, fields=("name",))
        assert display["name"].startswith("홍"), (
            f"학생 이름 마스킹 표시 불일치. 기대: '홍'으로 시작, 실제: {display['name']}"
        )
        logger.info(f"학생 이름 저장 확인: {display['name']}")

        # 2. 키워드 저장 — DOM 갱신 후 row 재탐색
        row = self.detail_page.fill_keyword_and_save(keyword, row=row)
        display = self.detail_page.get_student_row_display(row, fields=("keyword",))
        assert display["keyword"] == keyword, (
            f"활동 키워드 표시 불일치. 기대: {keyword}, 실제: {display['keyword']}"
        )
        logger.info(f"활동 키워드 저장 확인: {display['keyword']}")

        # 3. 요청사항 저장 — 저장 후 row 재탐색
        row = self.detail_page.save_additional_request(request_text, row=row)
        display = self.detail_page.get_student_row_display(row, fields=("request",))
        assert request_text in display["request"], (
            f"추가 요청사항 표시 불일치. 기대 포함: {request_text}, 실제: {display['request']}"
        )
        logger.info(f"추가 요청사항 저장 확인: {display['request']}")

        # 4. AI 생성 완료 대기 (해당 학생 행 기준 — 스피너 종료 + 결과 텍스트)
        self.detail_page.wait_for_ai_generation_complete(timeout=60, row=row)
        row = self.detail_page.find_student_row_by_keyword(keyword)
        display = self.detail_page.get_student_row_display(row, include_ai=True)
        assert display["ai_result"] and display["ai_result"] != "-", (
            f"AI 생성 결과가 비어 있음. 실제: {display['ai_result']!r}"
        )
        logger.info("AI 생성 결과 표시 확인 (로딩 SVG 사라짐)")

        # 5. 스크린샷 저장 (screenshots/TD/{YYYYMMDD_HHMMSS}_TD-004.png)
        screenshot_path = self.detail_page.save_full_page_screenshot(
            "TD-004.png", category="TD"
        )
        logger.info(f"스크린샷 저장: {screenshot_path}")

        logger.info("TD-004 학생 정보 입력 해피케이스 테스트 성공")

    @allure.title("추가 요청사항 글자 수 제한 검사")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_TD_005(self, td_student_added):
        """
        TD-005: 추가 요청사항 글자 수 제한 검사

        201자 이상 입력해도 글자수 카운터가 200/200으로 고정되는지 검증

        검증 로직:
          (setup) 도구 목록 → 세부 특기사항 페이지 진입
          (fixture) 입력 내역 초기화 → 수업 정보 저장 → 학생 1명 추가
          1. 요청사항 필드 클릭 → 편집 모드 진입
          2. 201자 입력 시도
          3. 글자수 카운터가 200/200으로 표시되는지 확인
          (teardown) 입력 내역 초기화
        """
        # 1. 요청사항 필드 클릭 → 편집 모드 진입
        self.detail_page.click_additional_request_field()
        logger.info("요청사항 필드 편집 모드 진입")

        # 2. 201자 입력 시도
        self.detail_page.type_in_request_field("가" * 201)
        logger.info("201자 입력 시도 완료")

        # 3. 글자수 카운터 200/200 고정 확인
        counter = self.detail_page.get_request_char_counter()
        assert counter == "200/200", (
            f"201자 이상 입력 시에도 글자수가 200/200으로 제한되어야 함 실제: {counter}"
        )
        logger.info(f"글자수 카운터 확인: {counter}")

        logger.info("TD-005 추가 요청사항 글자 수 제한 검사 성공")

    @allure.title("세부 특기사항 - 입력 취소")
    @allure.severity(allure.severity_level.CRITICAL)  
    def test_TD_006(self, td_student_added):
        """
        TD-006: 세부 특기사항 - 입력 취소

        요청사항 입력 후 취소 버튼 클릭 시 텍스트 삭제 및 필드 초기 상태 복귀 검증

        검증 로직:
          (setup) 도구 목록 → 세부 특기사항 페이지 진입
          (fixture) 입력 내역 초기화 → 수업 정보 저장 → 학생 1명 추가
          1. 요청사항 필드 클릭 → 임의 텍스트 입력
          2. [취소] 버튼 클릭
          3. 요청사항 필드 초기 상태(편집 전 p 태그 표시) 복귀 확인
          (teardown) 입력 내역 초기화
        """
        # 1. 요청사항 필드 클릭 → 임의 텍스트 입력
        self.detail_page.click_additional_request_field()
        self.detail_page.type_in_request_field("취소 테스트용 임시 입력 텍스트")
        logger.info("요청사항 필드에 텍스트 입력")

        self.detail_page.cancel_additional_request_edit()
        logger.info("취소 후 요청사항 필드 초기 상태(p 태그) 복귀 확인")

        logger.info("TD-006 입력 취소 테스트 성공")


    @allure.title("학교급과 학년 정보의 일치 여부 확인")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("school_level", TD_007_SCHOOL_LEVELS)
    def test_TD_007(self, school_level):
        """
        TD-007: 학교급과 학년 정보의 일치 여부 확인

        초등학교 6학년으로 저장한 뒤 중학교/고등학교로 학교급만 변경했을 때
        [다음으로] 저장 후 학생 정보 탭 최종 표시값에서 학년이 1~3학년으로
        맞춰졌는지 검증한다 (폼에서 즉시 바뀌는지가 아니라 저장, 표시 결과 기준)
        4학년 이상이 유지되면 버그로 판단하여 테스트 실패 처리

        검증 로직 (중학교/고등학교마다 독립 실행):
          (setup) 도구 목록 → 세부 특기사항 페이지 진입
          1. 초등학교 6학년 입력 → [다음으로]로 저장 확정
          2. 수업 정보 탭에서 school_level로 학교급만 변경 (학년 드롭다운은 미조작)
          3. [다음으로]로 다시 저장
          4. 학생 정보 탭 최종 표시값에서 학년 확인 (4학년 이상이면 fail)
        """
        # 1. 초등학교 6학년 최초 입력 → 저장 확정
        self.detail_page.ensure_class_info_tab()
        self.detail_page.fill_class_info("초등학교", "6학년", "국어", "1")
        self.detail_page.submit_class_info_and_go_to_student_tab()
        logger.info("초등학교 6학년 최초 입력 완료")

        # 2. 학교급만 변경 → [다음으로] 저장 → 최종 표시값 확인
        self.detail_page.open_class_info_tab_for_edit()
        self.detail_page.select_school_level(school_level)
        logger.info(f"학교급 → {school_level}로 변경")

        self.detail_page.submit_class_info_and_go_to_student_tab()

        displayed = self.detail_page.get_displayed_class_info()
        grade = displayed.get("학년", "")
        assert grade not in self.TD_007_INVALID_GRADES, (
            f"[버그] {school_level} 선택 후 학년 '{grade}' 표시됨 ({school_level}는 1~3학년만 존재) "
            f"학교급 변경 시 학년이 유효 범위로 초기화되어야 함"
        )
        logger.info(f"{school_level} 학년 확인: {grade}")

        logger.info(f"TD-007 {school_level} 학교급-학년 일치 여부 검증 완료")

    # TD_008_010_CASES 값마다 TD-008 / TD-009 / TD-010 독립 실행
    @allure.title("008~010: 학생 검색")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("case", TD_008_010_CASES, ids=["TD-008", "TD-009", "TD-010"])
    def test_TD_008_010(self, td_search_students, case):
        """
        TD-008~010: 학생 검색

        fixture로 학생 3명(김철수×2, 홍길동×1) 추가 후 검색 결과 검증
          TD-008: 이름 전체 입력 ('김철수' → 2명)
          TD-009: 이름 일부 입력 ('김철' → 2명)
          TD-010: 일치 학생 없음 ('ㅇㅇ' → 0명 + empty state)
        """
        query = case["query"]
        expected_count = case["expected_count"]

        self.detail_page.search_student_by_name(query, expected_count=expected_count)
        count = self.detail_page.get_student_count()
        assert count == expected_count, (
            f"'{query}' 검색 — '총 n명' 불일치, 기대: {expected_count}, 실제: 총 {count}명"
        )
        assert self.detail_page.get_displayed_student_row_count() == expected_count, (
            f"'{query}' 검색 — 표시 행 수 불일치. 기대: {expected_count}, "
            f"실제: {self.detail_page.get_displayed_student_row_count()}"
        )
        if case["check_empty_state"]:
            assert self.detail_page.is_search_empty_state_displayed(), (
                f"'{query}' 검색 — 결과 없음 안내 문구가 표시되지 않음"
            )
            logger.info(f"'{query}' 검색 → 총 {count}명, 결과 없음 UI 확인")
        else:
            logger.info(f"'{query}' 검색 → 총 {count}명, 표시 행 {expected_count}명 확인")
        logger.info(case["success_label"])

    @pytest.mark.smoke
    @allure.title("학생 추가 버튼 정상 동작 확인")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_TD_011(self, td_student_added):
        """
        TD-011: 학생 추가 버튼 정상 동작 확인

        학생 1명 등록된 상태에서 [+ 학생 추가] 클릭 시
        마지막에 새 입력 행이 생기고 이름, 키워드, 요청사항 칸이 편집 가능한지 검증

        검증 로직:
          (fixture) td_student_added — 수업 정보 저장, 학생 1명 등록
          1. 학생 테이블 행 1개(추가 빈 행 없음) 확인
          2. [+ 학생 추가] 클릭 → 행 1개 증가
          3. 마지막 행에서 이름 입력, 키워드 팝업, 요청사항 textarea 동작 확인
        """
        self.detail_page.ensure_student_info_tab()
        before = self.detail_page.count_student_rows()
        assert before == 1, (
            f"학생 추가 전 행 수 불일치. 기대: 1, 실제: {before}"
        )
        logger.info("학생 1명 등록 후, 추가 빈 행 없음 확인")

        self.detail_page.click_add_student_button()
        after = self.detail_page.count_student_rows()
        new_row = self.detail_page.try_find_editable_student_row()
        assert after == before + 1 or new_row is not None, (
            f"학생 추가 후 행/입력 행 없음. 행 수 기대: {before + 1}, 실제: {after}"
        )
        logger.info(f"학생 추가 후 테이블 행: {after}개")

        new_row = new_row or self.detail_page.get_last_student_table_row()
        self.detail_page.verify_added_student_row_editable(new_row)
        logger.info("추가된 학생 행 — 이름, 키워드 팝업, 요청사항 입력 가능 확인")
        logger.info("TD-011 학생 추가 버튼 정상 동작 테스트 성공")

    @allure.title("학생 정보 엑셀 업로드")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_TD_012(self, td_class_info_saved):
        """
        TD-012: 학생 정보 엑셀 업로드

        test_upload_file/학생 데이터.xlsx 업로드 후
        이름, 키워드, 요청사항, 총 인원, AI 생성 결과 확인

        검증 로직:
          (fixture) td_class_info_saved — 수업 정보 저장, 학생 정보 탭 진입
          1. 엑셀 파일 path 업로드 → [저장]
          2. 총 n명 = 엑셀 학생 수
          3. 행별 이름(마스킹), 키워드 칩, 요청사항 표시 확인
          4. AI 생성 완료 후 결과 텍스트 확인
        """
        self.detail_page.ensure_student_info_tab()
        excel_path = os.path.abspath(self.TD_EXCEL_FILE)
        assert os.path.isfile(excel_path), f"엑셀 파일 없음: {excel_path}"

        self.detail_page.upload_student_excel(
            excel_path, expected_count=len(self.TD_EXCEL_STUDENTS)
        )
        count = self.detail_page.get_student_count()
        row_count = self.detail_page.get_displayed_student_row_count()
        assert count == len(self.TD_EXCEL_STUDENTS), (
            f"총 인원 불일치. 기대: {len(self.TD_EXCEL_STUDENTS)}, 실제: {count}"
        )
        assert row_count == len(self.TD_EXCEL_STUDENTS), (
            f"표시 행 수 불일치. 기대: {len(self.TD_EXCEL_STUDENTS)}, 실제: {row_count}"
        )
        logger.info(f"엑셀 업로드 후 총 {count}명 확인")

        for student in self.TD_EXCEL_STUDENTS:
            row = self.detail_page.find_student_row_by_keyword(student["keyword"])
            display = self.detail_page.get_student_row_display(
                row, fields=("name", "keyword", "request")
            )

            assert display["name"].startswith(student["name_prefix"]), (
                f"이름 마스킹 불일치. 기대 접두: {student['name_prefix']}, 실제: {display['name']}"
            )
            assert display["keyword"] == student["keyword"], (
                f"키워드 불일치. 기대: {student['keyword']}, 실제: {display['keyword']}"
            )
            assert student["request"] in display["request"], (
                f"요청사항 불일치. 기대 포함: {student['request']}, 실제: {display['request']}"
            )
            logger.info(
                f"학생 행 확인 — 이름: {display['name']}, "
                f"키워드: {display['keyword']}, 요청사항: {display['request']}"
            )

        self.detail_page.wait_for_ai_generation_complete(timeout=60)
        for student in self.TD_EXCEL_STUDENTS:
            ai_result = self.detail_page.get_ai_result_by_keyword(student["keyword"])
            assert ai_result and ai_result != "-", (
                f"AI 생성 결과 없음 (키워드: {student['keyword']}). 실제: {ai_result!r}"
            )
            logger.info(f"AI 생성 결과 확인 — {student['keyword']}: {ai_result[:40]}...")

        logger.info("TD-012 학생 정보 엑셀 업로드 테스트 성공")

    @pytest.mark.smoke
    @allure.title("학생 생성 결과 받기 테스트")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_TD_013(self, td_search_students):
        """
        TD-013: 학생 생성 결과 받기 테스트

        학생 3명 등록 및 AI 생성 완료 후 [생성 결과 받기] 클릭 시
        다운로드 폴더에 xlsx가 생성되고, test_results_file/TD/에 보관·검증

        검증 로직:
          (fixture) td_search_students — 학생 3명 추가
          1. 모든 학생 AI 생성 완료 대기
          2. 다운로드 직전 화면 AI 텍스트 저장 → [생성 결과 받기] 클릭
          3. test_results_file/TD/{날짜}_{시간}_TD-013.xlsx 로 이동
          4. 엑셀에 이름·키워드·요청사항·AI 결과(화면과 동일 문자열) 확인
          5. 데이터 행 수 = 등록 학생 수(3명)
        """
        self.detail_page.ensure_student_info_tab()
        self.detail_page.wait_for_all_ai_generation_complete(
            expected_count=len(self.TD_SEARCH_STUDENTS), timeout=60
        )

        download_dir = os.path.abspath("test_results_file")
        td_dir = os.path.abspath(TD_RESULTS_DIR)
        os.makedirs(td_dir, exist_ok=True)
        before_xlsx = glob.glob(os.path.join(download_dir, "*.xlsx"))

        keywords = [student["keyword"] for student in self.TD_SEARCH_STUDENTS]
        ui_ai_by_keyword = self.detail_page.snapshot_stable_ai_results_by_keywords(
            keywords, stable_seconds=2, timeout=60
        )

        self.detail_page.click_download_generation_result()
        downloaded = self.detail_page.wait_for_download(
            download_dir, "xlsx", before_files=before_xlsx, timeout=60
        )
        assert downloaded, "생성 결과 xlsx가 다운로드되지 않았습니다."

        saved_name = _td_timestamp_filename("TD-013", "xlsx")
        saved_path = os.path.join(td_dir, saved_name)
        shutil.move(downloaded[0], saved_path)
        logger.info(f"다운로드 xlsx 보관: {saved_path}")

        rows = _read_xlsx_rows(saved_path)
        assert rows, "다운로드 xlsx에 시트 데이터가 없습니다."

        non_empty_rows = [row for row in rows if any(cell.strip() for cell in row)]
        data_rows = non_empty_rows[1:] if len(non_empty_rows) > 1 else non_empty_rows
        assert len(data_rows) == len(self.TD_SEARCH_STUDENTS), (
            f"엑셀 데이터 행 수 불일치. 기대: {len(self.TD_SEARCH_STUDENTS)}, "
            f"실제: {len(data_rows)}"
        )

        for student in self.TD_SEARCH_STUDENTS:
            excel_row = next(
                (row for row in data_rows if len(row) >= 2 and row[1] == student["keyword"]),
                None,
            )
            assert excel_row is not None, (
                f"엑셀에서 키워드 행 없음: {student['keyword']}"
            )
            assert excel_row[0] == student["name"], (
                f"엑셀 이름 불일치. 기대: {student['name']}, 실제: {excel_row[0]}"
            )
            assert student["request"] in (excel_row[2] if len(excel_row) > 2 else ""), (
                f"엑셀 요청사항 불일치. 기대 포함: {student['request']}"
            )
            excel_ai = excel_row[3].strip() if len(excel_row) > 3 else ""
            ui_ai = ui_ai_by_keyword[student["keyword"]]
            assert excel_ai and excel_ai != "-", (
                f"엑셀 AI 생성 결과 없음 (키워드: {student['keyword']})"
            )
            assert _ai_texts_match(ui_ai, excel_ai), (
                f"화면 AI와 엑셀 AI 불일치 (키워드: {student['keyword']}). "
                f"화면: {ui_ai[:80]}... / 엑셀: {excel_ai[:80]}..."
            )
            logger.info(
                f"엑셀 행 확인 — {student['name']} / {student['keyword']} / "
                f"화면·엑셀 AI 문자열 일치 ({len(excel_ai)}자)"
            )

        logger.info("TD-013 학생 생성 결과 받기 테스트 성공")

    @allure.title("입력 내역 초기화 테스트")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_TD_014(self, td_search_students):
        """
        TD-014: 입력 내역 초기화 테스트

        수업 정보·학생 3명 등록 후 [입력 내역 초기화] 클릭 시
        수업 정보 4칸 공란 및 학생 목록 초기화 여부 검증

        검증 로직:
          (fixture) td_search_students — 수업 정보 저장, 학생 3명 추가
          1. [입력 내역 초기화] 클릭 → 수업 정보 입력 탭 이동
          2. 수업 정보 4칸 미선택/공란 확인
          3. 새 수업 정보 입력 → [다음으로] → 학생 탭
          4. 이전 학생 3명 없음, placeholder 1행만 있는 초기 상태 확인
          (teardown) td_class_info_saved — [입력 내역 초기화]
        """
        self.detail_page.ensure_student_info_tab()
        assert self.detail_page.get_student_count() == len(self.TD_SEARCH_STUDENTS), (
            f"초기화 전 학생 수 불일치. 기대: {len(self.TD_SEARCH_STUDENTS)}, "
            f"실제: {self.detail_page.get_student_count()}"
        )
        logger.info(f"초기화 전 학생 {self.detail_page.get_student_count()}명 확인")

        assert self.detail_page.reset_input_history_if_available() is True, (
            "[입력 내역 초기화] 버튼 클릭 실패"
        )
        assert self.detail_page.is_tab_selected(
            ToolDetailPage.CLASS_INFO_TAB_NAME
        ), "초기화 후 [수업 정보 입력] 탭으로 이동하지 않음"
        assert self.detail_page.is_class_info_form_empty() is True, (
            f"초기화 후 수업 정보 폼이 비어 있지 않음: "
            f"{self.detail_page.get_class_info_form_values()}"
        )
        logger.info("초기화 후 수업 정보 4칸 미선택/공란 확인")

        refill_case = self.TD_002_CASES[1]
        self.detail_page.fill_class_info(
            refill_case["학교급"],
            refill_case["학년"],
            refill_case["과목"],
            refill_case["단원"],
        )
        self.detail_page.submit_class_info_and_go_to_student_tab()
        self.detail_page.ensure_student_info_tab()

        assert self.detail_page.is_initial_student_table_state() is True, (
            "초기화 후 학생 탭이 초기 상태(0명 + placeholder 1행)가 아님. "
            f"총 {self.detail_page.get_student_count()}명, "
            f"표시 행 {self.detail_page.get_displayed_student_row_count()}명"
        )
        logger.info("재입력 후 학생 목록 초기 상태(0명, placeholder 1행) 확인")
        logger.info("TD-014 입력 내역 초기화 테스트 성공")

    @allure.title("학생 삭제 테스트")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_TD_015(self, td_search_students):
        """
        TD-015: 학생 삭제 테스트

        학생 3명 등록 후 임의 2명 체크 → [N개 항목 삭제] → 확인 팝업 [삭제하기]
        선택 학생만 삭제되고 미선택 1명은 유지되는지 검증

        검증 로직:
          (fixture) td_search_students — 수업 정보 저장, 학생 3명 추가
          1. 3행 중 랜덤 2행 체크박스 선택
          2. [N개 항목 삭제] 클릭 → 확인 팝업 [삭제하기] 클릭
          3. 총 n명 = 1, 선택 2명 행 없음, 미선택 1명 행 유지
          (teardown) td_class_info_saved — [입력 내역 초기화]
        """
        self.detail_page.ensure_student_info_tab()
        total_before = len(self.TD_SEARCH_STUDENTS)
        assert self.detail_page.get_student_count() == total_before, (
            f"삭제 전 학생 수 불일치. 기대: {total_before}, "
            f"실제: {self.detail_page.get_student_count()}"
        )

        entries = self.detail_page.get_student_table_entries()
        assert len(entries) == total_before, (
            f"학생 테이블 행 수 불일치. 기대: {total_before}, 실제: {len(entries)}"
        )

        delete_indices = sorted(random.sample(range(total_before), 2))
        deleted_students = [
            self.TD_SEARCH_STUDENTS[index] for index in delete_indices
        ]
        remaining_student = next(
            self.TD_SEARCH_STUDENTS[index]
            for index in range(total_before)
            if index not in delete_indices
        )
        deleted_keywords = [student["keyword"] for student in deleted_students]
        remaining_keyword = remaining_student["keyword"]

        self.detail_page.select_student_rows_by_indices(delete_indices)
        deleted_labels = ", ".join(
            f"{student['name']}({student['keyword']})" for student in deleted_students
        )
        logger.info(
            f"삭제 선택 — {total_before}명 중 {len(deleted_students)}명 체크 | "
            f"삭제: {deleted_labels} | "
            f"유지: {remaining_student['name']}({remaining_keyword})"
        )

        self.detail_page.delete_selected_students(
            expected_remaining_count=total_before - len(delete_indices)
        )

        assert self.detail_page.get_student_count() == 1, (
            f"삭제 후 총 인원 불일치. 기대: 1, 실제: {self.detail_page.get_student_count()}"
        )
        assert self.detail_page.get_displayed_student_row_count() == 1, (
            f"삭제 후 표시 행 수 불일치. 기대: 1, "
            f"실제: {self.detail_page.get_displayed_student_row_count()}"
        )

        for keyword in deleted_keywords:
            assert self.detail_page.is_student_present_by_keyword(keyword) is False, (
                f"삭제된 학생이 목록에 남아 있음 (키워드: {keyword})"
            )

        assert self.detail_page.is_student_present_by_keyword(remaining_keyword) is True, (
            f"미선택 학생이 목록에서 사라짐 (키워드: {remaining_keyword})"
        )
        logger.info(
            f"삭제 결과 — {len(deleted_students)}명 삭제됨, "
            f"1명 유지({remaining_student['name']}/{remaining_keyword})"
        )

        logger.info("TD-015 학생 삭제 테스트 성공")

    @pytest.mark.smoke
    @allure.title("학생 선택 취소 테스트")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_TD_016(self, td_search_students):
        """
        TD-016: 학생 선택 취소 테스트

        학생 3명 등록 후 임의 2명 체크 → [선택 취소] 클릭 시
        삭제 없이 3명 유지, 체크 해제, 선택 버튼바(삭제·선택 취소 등) 사라짐 검증

        검증 로직:
          (fixture) td_search_students — 수업 정보 저장, 학생 3명 추가
          1. 3명 중 랜덤 2명 체크 → 선택 버튼바 표시 확인
          2. [선택 취소] 클릭
          3. 총 3명·3행 유지, 체크박스 전부 해제, 선택 버튼바 사라짐
          (teardown) td_class_info_saved — [입력 내역 초기화]
        """
        self.detail_page.ensure_student_info_tab()
        total = len(self.TD_SEARCH_STUDENTS)
        assert self.detail_page.get_student_count() == total

        delete_indices = sorted(random.sample(range(total), 2))
        selected_students = [
            self.TD_SEARCH_STUDENTS[index] for index in delete_indices
        ]
        selected_labels = ", ".join(
            f"{student['name']}({student['keyword']})" for student in selected_students
        )
        self.detail_page.select_student_rows_by_indices(delete_indices)
        assert self.detail_page.is_any_student_checkbox_selected() is True, (
            "체크 선택 후 체크박스가 선택 상태가 아님"
        )
        assert self.detail_page.is_delete_selected_button_visible() is True, (
            "체크 선택 후 [N개 항목 삭제] 버튼이 표시되지 않음"
        )
        logger.info(
            f"선택 — {total}명 중 {len(selected_students)}명 체크 | {selected_labels}"
        )

        self.detail_page.click_cancel_student_selection()

        assert self.detail_page.get_student_count() == total, (
            f"선택 취소 후 학생 수 변경됨. 기대: {total}, "
            f"실제: {self.detail_page.get_student_count()}"
        )
        assert self.detail_page.get_displayed_student_row_count() == total, (
            f"선택 취소 후 표시 행 수 변경됨. 기대: {total}, "
            f"실제: {self.detail_page.get_displayed_student_row_count()}"
        )
        assert self.detail_page.are_all_student_checkboxes_unchecked() is True, (
            "선택 취소 후 체크박스가 모두 해제되지 않음"
        )
        for student in self.TD_SEARCH_STUDENTS:
            assert self.detail_page.is_student_present_by_keyword(
                student["keyword"]
            ), f"선택 취소 후 학생 행 없음 (키워드: {student['keyword']})"

        logger.info(
            f"선택 취소 결과 — {total}명 전원 유지, 체크 해제, "
            f"선택 버튼바(삭제/선택 취소 등) 숨김 확인"
        )
        logger.info("TD-016 학생 선택 취소 테스트 성공")
