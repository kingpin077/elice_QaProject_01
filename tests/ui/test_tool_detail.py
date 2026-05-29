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
import pytest

from pages.tool_detail_page import ToolDetailPage
from pages.tool_page import ToolPage

logger = logging.getLogger(__name__)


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
        TD-005~006용. td_class_info_saved로 수업 정보 준비(초기화 포함) 후
        학생 1명 추가(이름, 키워드, 요청사항)

        teardown(입력 내역 초기화)은 td_class_info_saved가 담당.
        """
        self.detail_page.ensure_student_info_tab()
        # 1. 이름이 적히지 않은 새 placeholder 행에 이름 저장 → row 확보
        row = self.detail_page.fill_student_name_and_save(self.TD_SETUP_STUDENT_NAME)
        # 2. 이름 저장 후엔 placeholder가 사라지므로 1단계 row를 그대로 사용
        self.detail_page.fill_keyword_and_save(self.TD_SETUP_KEYWORD, row=row)
        # 3. 키워드 저장 직후 동일 row 사용 (학생 1명 setup — 키워드 칩 재탐색 불필요)
        self.detail_page.save_additional_request(self.TD_SETUP_REQUEST, row=row)
        self.detail_page.wait_for_ai_generation_complete(timeout=30)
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
        TD-008~010용. 수업 정보 저장 후 학생 3명 추가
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

        self.tool_page.click_tool_by_index(ToolDetailPage.TOOL_INDEX)   # 0번을 인자로 넣어 세부 특기사항으로 이동
        self.detail_page.wait_for_page_loaded()  # 세부 특기사항 페이지 로드 대기 (화면에 [도구 목록] 버튼이 보이면 로드 완료)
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
        name_display = self.detail_page.get_student_name_display()
        assert name_display.startswith("홍"), (
            f"학생 이름 마스킹 표시 불일치. 기대: '홍'으로 시작, 실제: {name_display}"
        )
        logger.info(f"학생 이름 저장 확인: {name_display}")

        # 2. 이름 저장 후엔 placeholder가 사라지므로 1단계 row를 그대로 사용
        self.detail_page.fill_keyword_and_save(keyword, row=row)
        keyword_display = self.detail_page.get_keyword_display()
        assert keyword_display == keyword, (
            f"활동 키워드 표시 불일치. 기대: {keyword}, 실제: {keyword_display}"
        )
        logger.info(f"활동 키워드 저장 확인: {keyword_display}")

        # 3. 키워드 저장 후 DOM 갱신 대비 — 3열(활동 키워드) 칩 텍스트로 행 재탐색
        row = self.detail_page._find_student_row_by_keyword(keyword)
        self.detail_page.save_additional_request(request_text, row=row)
        request_display = self.detail_page.get_request_display()
        assert request_text in request_display, (
            f"추가 요청사항 표시 불일치. 기대 포함: {request_text}, 실제: {request_display}"
        )
        logger.info(f"추가 요청사항 저장 확인: {request_display}")

        # 4. AI 생성 로딩 SVG 사라짐 대기
        self.detail_page.wait_for_ai_generation_complete(timeout=30)
        spinners = self.detail_page.driver.find_elements(*ToolDetailPage.AI_LOADING_SPINNER)
        assert not any(s.is_displayed() for s in spinners), (
            "AI 생성 완료 후에도 로딩 스피너가 표시됨"
        )
        ai_result = self.detail_page.get_ai_result_display()
        assert ai_result and ai_result != "-", (
            f"AI 생성 결과가 비어 있음. 실제: {ai_result!r}"
        )
        logger.info("AI 생성 결과 표시 확인 (로딩 SVG 사라짐)")

        # 5. 스크린샷 저장
        screenshot_dir = "screenshots/TD"
        os.makedirs(screenshot_dir, exist_ok=True)
        existing = glob.glob(f"{screenshot_dir}/TD-004_*.png")
        screenshot_name = f"TD-004_학생정보입력_{len(existing) + 1}.png"
        screenshot_path = self.detail_page.save_full_page_screenshot(
            screenshot_name, folder_name=screenshot_dir
        )
        logger.info(f"스크린샷 저장: {screenshot_path}")

        logger.info("TD-004 학생 정보 입력 해피케이스 테스트 성공")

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

        # 2. 취소 버튼 클릭
        cancel_btn = self.detail_page.get_request_action_button(ToolDetailPage.CANCEL_BUTTON_TEXT)
        cancel_btn.click()
        logger.info("취소 버튼 클릭")

        # 3. 초기 상태(p 태그 표시) 복귀 확인
        self.detail_page.wait_for_request_field_closed()
        logger.info("취소 후 요청사항 필드 초기 상태(p 태그) 복귀 확인")

        logger.info("TD-006 입력 취소 테스트 성공")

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
    @pytest.mark.parametrize("case", TD_008_010_CASES, ids=["TD-008", "TD-009", "TD-010"])
    def test_TD_008_010(self, td_search_students, case):
        """
        TD-008~010: 학생 검색

        fixture로 학생 3명(김철수×2, 홍길동×1) 추가 후 검색 결과 검증
          TD-008: 이름 전체 입력 ('김철수' → 2명)
          TD-009: 이름 일부 입력 ('김철' → 2명)
          TD-010: 일치 학생 없음 ('ㅇㅇ' → 0명 + empty state)
        """
        query = case["query"]  # TD_008_010_CASES — 검색어 (김철수 / 김철 / ㅇㅇ)
        expected_count = case["expected_count"]  # 기대 '총 n명' 및 표시 행 수

        # 1. 검색어 입력 — expected_count까지 필터 반영 대기
        self.detail_page.search_student_by_name(query, expected_count=expected_count)   # 검색어 입력 및 필터 반영 대기
        count = self.detail_page.get_student_count()   # '총 n명' 텍스트를 읽어 int로 반환
        # 2. 검색창 우측 '총 n명' 텍스트 확인
        assert count == expected_count, (
            f"'{query}' 검색 — '총 n명' 불일치. 기대: {expected_count}, 실제: 총 {count}명"
        )
        # 3. tbody 학생 데이터 행 수 확인 (검색 결과가 없을 때 뜨는 tfoot empty 행 제외)
        assert self.detail_page.get_displayed_student_row_count() == expected_count, (   # 표시된 학생 데이터 행 수 확인
            f"'{query}' 검색 — 표시 행 수 불일치. 기대: {expected_count}, " # 이 경우엔 2명만 떠야 함
            f"실제: {self.detail_page.get_displayed_student_row_count()}"
        )
        # 4. TD-010만 — 화면 중앙에 뜨는(이미지,안내 문구) 표시 확인
        if case["check_empty_state"]:   # 검색 결과 없음을 유도하는 케이스
            assert self.detail_page.is_search_empty_state_displayed(), (
                f"'{query}' 검색 — 결과 없음 안내 문구가 표시되지 않음"
            )
            logger.info(f"'{query}' 검색 → 총 {count}명, 결과 없음 UI 확인")
        else:
            logger.info(f"'{query}' 검색 → 총 {count}명, 표시 행 {expected_count}명 확인")
        logger.info(case["success_label"])
