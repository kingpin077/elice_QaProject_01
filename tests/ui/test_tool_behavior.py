# -*- coding: utf-8 -*-
import logging
import os

import allure
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from pages.tool_behavior_page import ToolBehaviorPage

logger = logging.getLogger(__name__)


# =========================================================
# Fixtures
# =========================================================

@pytest.fixture
def behavior_page(logged_in_driver, base_url):
    """행동특성 페이지 진입까지 완료된 페이지 객체 (TB-001용)"""
    page = ToolBehaviorPage(logged_in_driver, base_url)
    page.navigate_to_tool_behavior_page()
    return page


@pytest.fixture
def behavior_page_with_level(logged_in_driver, base_url):
    """학교급 선택 + 학생 정보 입력 탭까지 완료"""
    page = ToolBehaviorPage(logged_in_driver, base_url)
    page.navigate_to_tool_behavior_page()
    page.select_school_level("고등학교")
    page.click_next()
    return page


@pytest.fixture
def behavior_page_with_students(logged_in_driver, base_url):
    """학교급 선택 + 학생 3명 + AI 결과까지 완료 (TB-006~014용)"""
    page = ToolBehaviorPage(logged_in_driver, base_url)
    page.navigate_to_tool_behavior_page()
    page.select_school_level("고등학교")
    page.click_next()

    students = [
        ("이춘향", ["예의 바르고 배려심 있음", "책임감 있게 역할 수행", "규칙과 약속을 잘 지킴"]),
        ("김지성", ["예의 바르고 배려심 있음", "책임감 있게 역할 수행", "규칙과 약속을 잘 지킴"]),
        ("홍길동", ["예의 바르고 배려심 있음", "책임감 있게 역할 수행", "규칙과 약속을 잘 지킴"]),
    ]

    for name, keywords in students:
        add_btn = page.wait.until(EC.element_to_be_clickable(page.ADD_STUDENT_BUTTON))
        add_btn.click()
        page.add_new_student(name)
        page.select_activity_keywords(keywords)

    page.verify_ai_generation_result(timeout=120)
    return page


# =========================================================
# [E2E 플로우 테스트]
# =========================================================
@allure.feature("도구 기능")
@allure.story("행동특성 및 종합의견")
class TestBehaviorFlow:
    """
    행동특성 및 종합의견 전체 플로우 E2E 테스트.
    해피케이스와 예외케이스를 각각 하나의 def로 묶어서 실행한다.
    """

    @pytest.mark.smoke
    @allure.title("전체 플로우 - 해피케이스")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_happy_case(self, logged_in_driver, base_url):
        """
        해피케이스: 학교급 선택 → 학생 추가 → 키워드 선택 → AI 생성 →
                   키워드 변경 → 재생성 → 검색 → 학교급 변경 → 다운로드까지 전체 플로우
        """
        logger.info("[E2E 시작] 해피케이스 전체 플로우")
        page = ToolBehaviorPage(logged_in_driver, base_url)
        page.navigate_to_tool_behavior_page()

        with allure.step("TB-001: 학교급 선택"):
            page.select_school_level("고등학교")
            page.click_next()

        with allure.step("TB-002: 학생 추가 및 AI 생성"):
            add_btn = page.wait.until(EC.element_to_be_clickable(page.ADD_STUDENT_BUTTON))
            add_btn.click()
            page.add_new_student("이춘향")
            page.select_activity_keywords([
                "예의 바르고 배려심 있음", "책임감 있게 역할 수행", "규칙과 약속을 잘 지킴"
            ])
            ai_result = page.verify_ai_generation_result(timeout=60)
            assert ai_result and len(ai_result.strip()) > 5

        with allure.step("TB-004: 엑셀 업로드로 학생 추가"):
            before_text = page.get_student_count_text()
            file_path = os.path.abspath("test_upload_file/학생 데이터.xlsx")
            page.upload_student_excel(file_path)
            page.verify_students_uploaded(["김지성", "홍길동"], before_text)

        with allure.step("TB-007: 학생 검색"):
            WebDriverWait(logged_in_driver, 10).until(
                lambda d: len(d.find_elements(*page.STUDENT_NAME_CELLS)) > 0
            )
            all_names = page.get_visible_student_names()
            page.search_student("이")
            result_names = page.get_visible_student_names()
            assert len(result_names) < len(all_names)

        with allure.step("TB-009: 키워드 변경 후 AI 재생성"):
            page.search_student("")
            before_result = page.get_current_ai_result(index=0)
            page.change_activity_keywords(
                remove_keywords=["예의 바르고 배려심 있음", "책임감 있게 역할 수행", "규칙과 약속을 잘 지킴"],
                add_keywords=["성실하고 꾸준한 태도", "긍정적인 마음가짐", "차분하고 침착함"]
            )
            new_result = page.verify_ai_generation_result(timeout=60)
            assert new_result and new_result != before_result

        with allure.step("TB-006: 학교급 변경"):
            page.click_edit_school_level_icon()
            page.select_school_level("중학교")
            page.click_next()
            page.confirm_modify_popup()
            assert "중학교" in page.get_current_school_level()
            page.verify_ai_generation_result(timeout=60)

        with allure.step("TB-005: 생성 결과 다운로드"):
            download_dir = os.path.abspath("test_results_file")
            page.click_generate_result()
            file_name = page.verify_result_file_downloaded(download_dir)
            assert file_name

        with allure.step("TB-014: 도구 목록으로 이동"):
            page.click_tool_list_link()
            assert page.is_on_tool_list_page()

        logger.info("[E2E 완료] 해피케이스 전체 플로우 성공!")

    @allure.title("전체 플로우 - 예외케이스")
    @allure.severity(allure.severity_level.NORMAL)
    def test_exception_case(self, logged_in_driver, base_url):
        """
        예외케이스: 키워드 미선택 시 학생 추가 차단 → 초기화 취소 → 선택 취소 검증
        """
        logger.info("[E2E 시작] 예외케이스 플로우")
        page = ToolBehaviorPage(logged_in_driver, base_url)
        page.navigate_to_tool_behavior_page()
        page.select_school_level("고등학교")
        page.click_next()

        with allure.step("TB-003: 키워드 없이 학생 추가 차단"):
            add_btn = page.wait.until(EC.element_to_be_clickable(page.ADD_STUDENT_BUTTON))
            add_btn.click()
            page.add_new_student("박지성")
            before_text, after_text = page.try_add_student_without_keyword(try_count=3)
            assert before_text == after_text

        with allure.step("이후 테스트를 위해 학생 추가"):
            add_btn = page.wait.until(EC.element_to_be_clickable(page.ADD_STUDENT_BUTTON))
            add_btn.click()
            page.add_new_student("이춘향")
            page.select_activity_keywords([
                "예의 바르고 배려심 있음", "책임감 있게 역할 수행", "규칙과 약속을 잘 지킴"
            ])
            page.verify_ai_generation_result(timeout=60)

        with allure.step("TB-008: 초기화 취소 시 데이터 유지"):
            initial_count = page.get_student_count_text()
            page.click_reset_button()
            page.click_reset_cancel_button()
            WebDriverWait(logged_in_driver, 5).until(
                lambda d: "학생 정보 입력 및 생성" in d.page_source
            )
            assert page.get_student_count_text() == initial_count

        with allure.step("TB-010: 전체선택 후 해제"):
            page.click_select_all_checkbox()
            assert page.get_checked_student_count() > 0
            page.click_select_all_checkbox()
            assert page.get_checked_student_count() == 0

        with allure.step("TB-013: 선택 취소 버튼"):
            page.click_select_all_checkbox()
            assert page.is_deselect_button_visible()
            page.click_deselect_button()
            WebDriverWait(logged_in_driver, 5).until(
                lambda d: page.get_checked_student_count() == 0
            )
            assert page.get_checked_student_count() == 0

        logger.info("[E2E 완료] 예외케이스 플로우 성공!")


# =========================================================
# [개별 케이스 테스트]
# =========================================================

@allure.feature("도구 기능")
@allure.story("행동특성 및 종합의견")
class TestBehaviorCases:
    """
    행동특성 및 종합의견 개별 테스트 케이스.
    E2E 플로우 중 특정 부분에서 실패 시 해당 케이스만 독립적으로 재실행한다.
    """

    # -------------------------------------------------------
    # TB-001: 학교급 선택
    # -------------------------------------------------------
    @pytest.mark.smoke
    @allure.title("학교급 선택")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("level", ["초등학교", "중학교", "고등학교"])
    def test_TB001_select_school_level(self, behavior_page, level):
        """학교급 선택 후 다음 단계로 이동한다. (초등/중/고 전체 검증)"""
        logger.info(f"[TB-001] 학교급 선택: {level}")
        with allure.step(f"학교급 '{level}' 선택"):
            behavior_page.select_school_level(level)
        with allure.step("다음으로 버튼 클릭"):
            behavior_page.click_next()
        logger.info(f"[TB-001] 성공! ({level})")

    # -------------------------------------------------------
    # TB-002: 학생 추가 및 AI 생성
    # -------------------------------------------------------
    @pytest.mark.smoke
    @allure.title("학생 추가 및 AI 생성")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_TB002_student_record_generation(self, behavior_page_with_level):
        """학생 추가 → 키워드 선택 → AI 결과 생성 검증"""
        logger.info("[TB-002] 학생 등록 및 AI 생성")
        with allure.step("학생 추가"):
            behavior_page_with_level.add_new_student("이춘향")
        with allure.step("활동 키워드 선택"):
            behavior_page_with_level.select_activity_keywords([
                "예의 바르고 배려심 있음", "책임감 있게 역할 수행", "규칙과 약속을 잘 지킴"
            ])
        with allure.step("AI 결과 생성 검증"):
            ai_result = behavior_page_with_level.verify_ai_generation_result(timeout=60)
            assert ai_result and ai_result != "-" and len(ai_result.strip()) > 5
        logger.info("[TB-002] 성공!")

    # -------------------------------------------------------
    # TB-003: 키워드 미선택 시 학생 추가 차단
    # -------------------------------------------------------
    @allure.title("키워드 미선택 시 학생 추가 차단")
    @allure.severity(allure.severity_level.NORMAL)
    def test_TB003_add_blocked_without_keyword(self, behavior_page_with_level):
        """키워드 없이 학생 추가 시 차단되는지 검증"""
        logger.info("[TB-003] 키워드 미선택 학생 추가 차단")
        with allure.step("학생 추가 버튼 클릭 후 이름 입력"):
            add_btn = behavior_page_with_level.wait.until(
                EC.element_to_be_clickable(behavior_page_with_level.ADD_STUDENT_BUTTON)
            )
            add_btn.click()
            behavior_page_with_level.add_new_student("박지성")
        with allure.step("학생 추가 버튼 3번 클릭 후 학생 수 변화 없음 검증"):
            before_text, after_text = behavior_page_with_level.try_add_student_without_keyword(try_count=3)
            assert before_text == after_text
        logger.info("[TB-003] 성공!")

    # -------------------------------------------------------
    # TB-004: 엑셀 업로드
    # -------------------------------------------------------
    @allure.title("학생 정보 엑셀 업로드")
    @allure.severity(allure.severity_level.NORMAL)
    def test_TB004_upload_excel(self, behavior_page_with_level):
        """학생 정보 엑셀 업로드 후 목록에 추가되는지 검증"""
        logger.info("[TB-004] 엑셀 업로드")
        with allure.step("엑셀 파일 업로드"):
            file_path = os.path.abspath("test_upload_file/학생 데이터.xlsx")
            before_text = behavior_page_with_level.get_student_count_text()
            behavior_page_with_level.upload_student_excel(file_path)
        with allure.step("업로드된 학생 목록 검증"):
            behavior_page_with_level.verify_students_uploaded(["김지성", "홍길동"], before_text)
        logger.info("[TB-004] 성공!")

    # -------------------------------------------------------
    # TB-005: 생성 결과 다운로드
    # -------------------------------------------------------
    @pytest.mark.smoke
    @allure.title("생성 결과 다운로드")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_TB005_download_result(self, behavior_page_with_students):
        """생성 결과 받기 버튼 클릭 시 xlsx 파일 다운로드 검증"""
        logger.info("[TB-005] 생성 결과 다운로드")
        with allure.step("생성 결과 받기 버튼 클릭"):
            download_dir = os.path.abspath("test_results_file")
            behavior_page_with_students.click_generate_result()
        with allure.step("xlsx 파일 다운로드 확인"):
            file_name = behavior_page_with_students.verify_result_file_downloaded(download_dir)
            assert file_name
        logger.info(f"[TB-005] 성공! 파일: {file_name}")

    # -------------------------------------------------------
    # TB-006: 학교급 변경
    # -------------------------------------------------------
    @pytest.mark.smoke
    @allure.title("학교급 변경")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("method", ["icon", "tab"])
    def test_TB006_change_school_level(self, behavior_page_with_students, method):
        """연필 아이콘 또는 탭 클릭으로 학교급 변경 후 AI 결과 재생성 검증"""
        logger.info(f"[TB-006] 학교급 변경 방법: {method}")
        with allure.step(f"수업 정보 입력 탭으로 이동 ({method})"):
            if method == "icon":
                behavior_page_with_students.click_edit_school_level_icon()
            elif method == "tab":
                behavior_page_with_students.click_lesson_info_tab()
        with allure.step("학교급을 중학교로 변경"):
            behavior_page_with_students.select_school_level("중학교")
            behavior_page_with_students.click_next()
            behavior_page_with_students.confirm_modify_popup()
        with allure.step("학교급 변경 및 AI 재생성 검증"):
            assert "중학교" in behavior_page_with_students.get_current_school_level()
            ai_result = behavior_page_with_students.verify_ai_generation_result(timeout=60)
            assert ai_result and len(ai_result.strip()) > 5
        logger.info(f"[TB-006] 성공! 방법: {method}")

    @allure.title("학교급 변경 취소")
    @allure.severity(allure.severity_level.NORMAL)
    def test_TB006_cancel_school_level_change(self, behavior_page_with_students):
        """학교급 변경 팝업에서 취소 클릭 시 기존 학교급이 유지되는지 검증"""
        logger.info("[TB-006-C] 학교급 변경 취소")
        with allure.step("변경 전 학교급 저장"):
            before_level = behavior_page_with_students.get_current_school_level()
        with allure.step("학교급 변경 시도 후 팝업에서 취소"):
            behavior_page_with_students.click_edit_school_level_icon()
            behavior_page_with_students.select_school_level("중학교")
            behavior_page_with_students.click_next()
            cancel_btn = behavior_page_with_students.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "div[role='dialog'] button.MuiButton-containedInherit"))
            )
            cancel_btn.click()
        with allure.step("학생 정보 탭으로 이동 후 학교급 유지 확인"):
            tab_buttons = behavior_page_with_students.driver.find_elements(
                By.CSS_SELECTOR, "button[role='tab']"
            )
            for t in tab_buttons:
                if "학생 정보" in t.text:
                    t.click()
                    break
            WebDriverWait(behavior_page_with_students.driver, 10).until(
                lambda d: behavior_page_with_students.get_current_school_level() != ""
            )
            after_level = behavior_page_with_students.get_current_school_level()
            assert before_level == after_level
        logger.info("[TB-006-C] 성공!")

    # -------------------------------------------------------
    # TB-007: 학생 이름 검색
    # -------------------------------------------------------
    @allure.title("학생 이름 검색")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.parametrize("keyword,expected_match_fn", [
        ("이", lambda names: len(names) > 0 and all("이" in n for n in names)),
        ("홍길동", lambda names: len(names) == 1 and "홍" in names[0]),
        ("없는이름xyz", lambda names: len(names) == 0),
    ])
    def test_TB007_search_and_clear(self, behavior_page_with_students, keyword, expected_match_fn):
        """검색어 입력 → 결과 확인 → 검색어 초기화 → 전체 목록 복원까지 검증한다."""
        logger.info(f"[TB-007] 검색어: '{keyword}'")
        WebDriverWait(behavior_page_with_students.driver, 10).until(
            lambda d: len(d.find_elements(*behavior_page_with_students.STUDENT_NAME_CELLS)) > 0
        )
        total_before = len(behavior_page_with_students.get_visible_student_names())
        with allure.step(f"'{keyword}' 검색 및 결과 확인"):
            behavior_page_with_students.search_student(keyword)
            result_names = behavior_page_with_students.get_visible_student_names()
            assert expected_match_fn(result_names), (
                f"[실패] '{keyword}' 검색 결과가 예상과 다릅니다: {result_names}"
            )
        with allure.step("검색어 초기화 후 전체 목록 복원 확인"):
            behavior_page_with_students.search_student("")
            restored = behavior_page_with_students.get_visible_student_names()
            assert len(restored) == total_before
        logger.info(f"[TB-007] 성공! 검색어: '{keyword}'")

    # -------------------------------------------------------
    # TB-008: 입력 내역 초기화
    # -------------------------------------------------------
    @allure.title("입력 내역 초기화 취소")
    @allure.severity(allure.severity_level.NORMAL)
    def test_TB008_reset_cancel(self, behavior_page_with_students):
        """초기화 취소 시 기존 데이터 유지되는지 검증"""
        logger.info("[TB-008] 초기화 취소")
        with allure.step("초기 학생 수 저장"):
            initial_count = behavior_page_with_students.get_student_count_text()
            assert initial_count != "총 0명"
        with allure.step("초기화 버튼 클릭 후 취소"):
            behavior_page_with_students.click_reset_button()
            behavior_page_with_students.click_reset_cancel_button()
            WebDriverWait(behavior_page_with_students.driver, 5).until(
                lambda d: "학생 정보 입력 및 생성" in d.page_source
            )
        with allure.step("학생 데이터 유지 확인"):
            assert behavior_page_with_students.get_student_count_text() == initial_count
        logger.info("[TB-008] 성공!")

    # -------------------------------------------------------
    # TB-009: 키워드 변경 후 AI 재생성
    # -------------------------------------------------------
    @allure.title("키워드 변경 후 AI 재생성")
    @allure.severity(allure.severity_level.NORMAL)
    def test_TB009_change_keyword_and_regenerate(self, behavior_page_with_students):
        """키워드 변경 후 AI 결과가 달라지는지 검증"""
        logger.info("[TB-009] 키워드 변경 후 AI 재생성")
        WebDriverWait(behavior_page_with_students.driver, 10).until(
            lambda d: behavior_page_with_students.get_total_student_count_in_table() > 0
        )
        with allure.step("변경 전 AI 결과 저장"):
            before_result = behavior_page_with_students.get_current_ai_result(index=0)
        with allure.step("키워드 변경"):
            behavior_page_with_students.change_activity_keywords(
                remove_keywords=["예의 바르고 배려심 있음", "책임감 있게 역할 수행", "규칙과 약속을 잘 지킴"],
                add_keywords=["성실하고 꾸준한 태도", "긍정적인 마음가짐", "차분하고 침착함"]
            )
        with allure.step("AI 결과 재생성 및 변경 확인"):
            ai_result = behavior_page_with_students.verify_ai_generation_result(timeout=60)
            assert ai_result and len(ai_result.strip()) > 5
            assert ai_result != before_result
        logger.info("[TB-009] 성공!")

    # -------------------------------------------------------
    # TB-010: 학생 선택
    # -------------------------------------------------------
    @allure.title("학생 선택")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.parametrize("mode,expected_fn", [
        ("all", lambda page: page.get_checked_student_count() == page.get_total_student_count_in_table()),
        ("individual", lambda page: page.get_checked_student_count() == 1 and not page.is_select_all_checked()),
        ("deselect", lambda page: page.get_checked_student_count() == 0),
    ])
    def test_TB010_select_student(self, behavior_page_with_students, mode, expected_fn):
        """전체선택 / 개별선택 / 전체해제 시나리오를 검증한다."""
        logger.info(f"[TB-010] 선택 모드: {mode}")
        WebDriverWait(behavior_page_with_students.driver, 10).until(
            lambda d: behavior_page_with_students.get_total_student_count_in_table() > 0
        )
        with allure.step(f"'{mode}' 모드로 학생 선택"):
            if mode == "all":
                behavior_page_with_students.click_select_all_checkbox()
            elif mode == "individual":
                behavior_page_with_students.click_student_checkbox_by_index(0)
            elif mode == "deselect":
                behavior_page_with_students.click_select_all_checkbox()
                behavior_page_with_students.click_select_all_checkbox()
        with allure.step("선택 결과 검증"):
            assert expected_fn(behavior_page_with_students)
        logger.info(f"[TB-010] 성공! 모드: {mode}")

    # -------------------------------------------------------
    # TB-011: 항목 삭제
    # -------------------------------------------------------
    @allure.title("항목 삭제")
    @allure.severity(allure.severity_level.NORMAL)
    def test_TB011_delete_selected_students(self, behavior_page_with_students):
        """학생 선택 후 삭제 시 목록에서 제거되는지 검증"""
        logger.info("[TB-011] 항목 삭제")
        WebDriverWait(behavior_page_with_students.driver, 10).until(
            lambda d: behavior_page_with_students.get_total_student_count_in_table() > 0
        )
        with allure.step("삭제 전 학생 수 저장 및 학생 선택"):
            total_before = behavior_page_with_students.get_total_student_count_in_table()
            behavior_page_with_students.click_student_checkbox_by_index(0)
            assert behavior_page_with_students.is_delete_button_visible()
        with allure.step("항목 삭제 후 학생 수 감소 확인"):
            behavior_page_with_students.click_delete_button()
            WebDriverWait(behavior_page_with_students.driver, 10).until(
                lambda d: behavior_page_with_students.get_total_student_count_in_table() < total_before
            )
            assert behavior_page_with_students.get_total_student_count_in_table() == total_before - 1
        logger.info("[TB-011] 성공!")

    # -------------------------------------------------------
    # TB-012: 결과 다시 생성
    # -------------------------------------------------------
    @allure.title("결과 다시 생성")
    @allure.severity(allure.severity_level.NORMAL)
    def test_TB012_regenerate_ai_result(self, behavior_page_with_students):
        """학생 선택 후 결과 다시 생성 시 AI 결과가 바뀌는지 검증"""
        logger.info("[TB-012] 결과 다시 생성")
        WebDriverWait(behavior_page_with_students.driver, 10).until(
            lambda d: behavior_page_with_students.get_total_student_count_in_table() > 0
        )
        with allure.step("재생성 전 AI 결과 저장 및 학생 선택"):
            before_result = behavior_page_with_students.get_current_ai_result(index=0)
            behavior_page_with_students.click_student_checkbox_by_index(0)
            assert behavior_page_with_students.is_regenerate_button_visible()
        with allure.step("결과 다시 생성 후 변경 확인"):
            behavior_page_with_students.click_regenerate_button()
            ai_result = behavior_page_with_students.verify_ai_generation_result(timeout=60)
            assert ai_result and len(ai_result.strip()) > 5
            assert ai_result != before_result
        logger.info("[TB-012] 성공!")

    # -------------------------------------------------------
    # TB-013: 선택 취소
    # -------------------------------------------------------
    @allure.title("선택 취소")
    @allure.severity(allure.severity_level.MINOR)
    def test_TB013_deselect_students(self, behavior_page_with_students):
        """선택 취소 버튼 클릭 시 선택이 해제되는지 검증"""
        logger.info("[TB-013] 선택 취소")
        WebDriverWait(behavior_page_with_students.driver, 10).until(
            lambda d: behavior_page_with_students.get_total_student_count_in_table() > 0
        )
        with allure.step("전체 학생 선택"):
            behavior_page_with_students.click_select_all_checkbox()
            assert behavior_page_with_students.get_checked_student_count() > 0
            assert behavior_page_with_students.is_deselect_button_visible()
        with allure.step("선택 취소 후 해제 확인"):
            behavior_page_with_students.click_deselect_button()
            WebDriverWait(behavior_page_with_students.driver, 5).until(
                lambda d: behavior_page_with_students.get_checked_student_count() == 0
            )
            assert behavior_page_with_students.get_checked_student_count() == 0
        logger.info("[TB-013] 성공!")

    # -------------------------------------------------------
    # TB-014: 도구 목록으로 이동
    # -------------------------------------------------------
    @allure.title("도구 목록으로 이동")
    @allure.severity(allure.severity_level.MINOR)
    def test_TB014_navigate_to_tool_list(self, behavior_page_with_students):
        """도구 목록 breadcrumb 클릭 시 도구 목록 페이지로 이동하는지 검증"""
        logger.info("[TB-014] 도구 목록으로 이동")
        with allure.step("도구 목록 링크 클릭"):
            behavior_page_with_students.click_tool_list_link()
        with allure.step("도구 목록 페이지 이동 확인"):
            assert behavior_page_with_students.is_on_tool_list_page()
        logger.info("[TB-014] 성공!")