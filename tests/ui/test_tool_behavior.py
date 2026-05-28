# -*- coding: utf-8 -*-
import logging
import os
import time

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
    """학교급 선택 + 학생 정보 입력 탭까지 완료 (TB-002, 003, 004, 005용)"""
    page = ToolBehaviorPage(logged_in_driver, base_url)
    page.navigate_to_tool_behavior_page()
    page.select_school_level("고등학교")
    page.click_next()
    return page


@pytest.fixture
def behavior_page_with_students(logged_in_driver, base_url):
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
        # 학생 추가 버튼 먼저 클릭
        add_btn = page.wait.until(EC.element_to_be_clickable(page.ADD_STUDENT_BUTTON))
        add_btn.click()
        page.add_new_student(name)
        page.select_activity_keywords(keywords)

    page.verify_ai_generation_result(timeout=120)
    return page


# =========================================================
# [TB-001]
# =========================================================
def test_select_school_level(behavior_page):
    """
    시나리오: 도구 목록에서 '행동특성' 진입 후, 학교급을 골라 다음 단계로 이동한다.
    """
    logger.info("[테스트 시작] TB-001: 행동특성 및 종합의견 페이지로 이동합니다.")

    target_level = "고등학교"
    logger.info(f"[액션] 학교급을 '{target_level}'로 선택합니다.")
    behavior_page.select_school_level(target_level)

    logger.info("[액션] '다음으로' 버튼을 클릭합니다.")
    behavior_page.click_next()

    logger.info("[테스트 완료] TB-001이 성공적으로 수행되었습니다.")


# =========================================================
# [TB-002]
# =========================================================
def test_student_record_generation_flow(behavior_page_with_level):
    """
    시나리오: 학생을 새로 추가하고, 팝업창에서 아코디언을 열어 키워드를 선택한 뒤, AI 종합의견 결과를 최종 검증한다.
    """
    logger.info("[테스트 시작] TB-002: 학생 등록 및 AI 생성 시나리오를 시작합니다.")

    logger.info("[액션] 대상 학생을 추가하고 이름을 입력합니다.")
    behavior_page_with_level.add_new_student("이춘향")

    logger.info("[액션] 활동 키워드 팝업을 열어 대분류를 펼치고 키워드를 선택합니다.")
    behavior_page_with_level.select_activity_keywords([
        "예의 바르고 배려심 있음",
        "책임감 있게 역할 수행",
        "규칙과 약속을 잘 지킴"
    ])

    logger.info("[검증] AI 종합의견이 정상적으로 생성되는지 확인합니다.")
    ai_result = behavior_page_with_level.verify_ai_generation_result(timeout=60)

    assert ai_result is not None, "AI 생성 결과가 정상적으로 도출되지 않았습니다."
    assert ai_result != "-", "AI 생성 결과가 여전히 기본 대시('-') 상태에 머물러 있습니다."
    assert len(ai_result.strip()) > 5, "AI 생성 결과 문장이 너무 짧거나 비어있습니다."

    logger.info("[테스트 완료] TB-002 성공!")


# =========================================================
# [TB-003]
# =========================================================
def test_add_student_blocked_without_keyword(behavior_page_with_level):
    """
    시나리오: 이름만 입력된 학생이 있을 때 학생 추가 버튼을 3번 눌러도 추가가 안 됨을 검증한다.
    """
    logger.info("[테스트 시작] TB-003: 키워드 미선택 시 학생 추가 차단 검증")

    add_btn = behavior_page_with_level.wait.until(
        EC.element_to_be_clickable(behavior_page_with_level.ADD_STUDENT_BUTTON)
    )
    add_btn.click()
    logger.info("[액션] 학생 추가 버튼을 클릭해 입력 행을 열었습니다.")

    logger.info("[액션] 이름만 입력하고 키워드는 선택하지 않습니다.")
    behavior_page_with_level.add_new_student("박지성")

    logger.info("[액션] 학생 추가 버튼을 3번 클릭합니다.")
    before_text, after_text = behavior_page_with_level.try_add_student_without_keyword(try_count=3)

    assert before_text == after_text, (
        f"[실패] 학생이 추가되면 안 되는데 {before_text} → {after_text}로 변경되었습니다."
    )
    logger.info(f"[테스트 완료] TB-003 성공! 학생 수 변화 없음 ({before_text} 유지)")


# =========================================================
# [TB-004]
# =========================================================
def test_upload_student_excel(behavior_page_with_level):
    """
    시나리오: 학생 정보 엑셀 파일을 업로드하여 학생 목록에 추가되는지 검증한다.
    """
    logger.info("[테스트 시작] TB-004: 학생 정보 엑셀 업로드 검증")

    file_path = os.path.abspath("test_upload_file/학생 데이터.xlsx")
    logger.info(f"[확인] 업로드할 파일 경로: {file_path}")

    before_text = behavior_page_with_level.get_student_count_text()
    logger.info(f"[확인] 업로드 전 학생 수: {before_text}")

    behavior_page_with_level.upload_student_excel(file_path)
    behavior_page_with_level.verify_students_uploaded(["김지성", "홍길동"], before_text)

    logger.info(f"[테스트 완료] TB-004 성공! {before_text} → {behavior_page_with_level.get_student_count_text()}")


# =========================================================
# [TB-005]
# =========================================================
def test_download_generation_result(behavior_page_with_students):
    """
    시나리오: 생성 결과 받기 버튼을 클릭하여 xlsx 파일이 다운로드되는지 검증한다.
    """
    logger.info("[테스트 시작] TB-005: 생성 결과 받기 다운로드 검증")

    download_dir = os.path.abspath("test_results_file")

    behavior_page_with_students.click_generate_result()
    file_name = behavior_page_with_students.verify_result_file_downloaded(download_dir)

    logger.info(f"[테스트 완료] TB-005 성공! 다운로드된 파일: {file_name}")


# =========================================================
# [TB-006]
# =========================================================
def test_change_school_level_via_icon(behavior_page_with_students):
    """
    시나리오: 학교급 옆 연필 아이콘 클릭 → 수업 정보 입력 탭으로 이동 → 학교급 변경 →
              다음으로 버튼 클릭 → 수정하기 팝업 확인 → AI 생성 결과 재생성 검증
    """
    logger.info("[테스트 시작] TB-006-A: 연필 아이콘으로 학교급 변경 검증")

    logger.info("[액션] 연필 아이콘을 클릭해 수업 정보 입력 탭으로 이동합니다.")
    behavior_page_with_students.click_edit_school_level_icon()

    target_level = "중학교"
    logger.info(f"[액션] 학교급을 '{target_level}'로 변경합니다.")
    behavior_page_with_students.select_school_level(target_level)

    logger.info("[액션] '다음으로' 버튼을 클릭합니다.")
    behavior_page_with_students.click_next()

    logger.info("[액션] 수정하기 팝업에서 '수정하기'를 클릭합니다.")
    behavior_page_with_students.confirm_modify_popup()

    logger.info("[검증] 학교급이 변경되었는지 확인합니다.")
    displayed_level = behavior_page_with_students.get_current_school_level()
    assert target_level in displayed_level, (
        f"[실패] 학교급이 '{target_level}'로 변경되지 않았습니다. 현재: '{displayed_level}'"
    )

    logger.info("[검증] 변경된 학교급에 맞는 AI 생성 결과가 재생성되는지 확인합니다.")
    ai_result = behavior_page_with_students.verify_ai_generation_result(timeout=60)
    assert ai_result is not None and len(ai_result.strip()) > 5, \
        "AI 생성 결과가 재생성되지 않았습니다."

    logger.info(f"[테스트 완료] TB-006-A 성공! 학교급: {displayed_level}")


def test_change_school_level_via_tab(behavior_page_with_students):
    """
    시나리오: 수업 정보 입력 탭 직접 클릭 → 학교급 변경 → 다음으로 버튼 클릭 →
              수정하기 팝업 확인 → AI 생성 결과 재생성 검증
    """
    logger.info("[테스트 시작] TB-006-B: 수업 정보 입력 탭 직접 클릭으로 학교급 변경 검증")

    logger.info("[액션] 수업 정보 입력 탭을 직접 클릭합니다.")
    behavior_page_with_students.click_lesson_info_tab()

    target_level = "중학교"
    logger.info(f"[액션] 학교급을 '{target_level}'로 변경합니다.")
    behavior_page_with_students.select_school_level(target_level)

    logger.info("[액션] '다음으로' 버튼을 클릭합니다.")
    behavior_page_with_students.click_next()

    logger.info("[액션] 수정하기 팝업에서 '수정하기'를 클릭합니다.")
    behavior_page_with_students.confirm_modify_popup()

    logger.info("[검증] 학교급이 변경되었는지 확인합니다.")
    displayed_level = behavior_page_with_students.get_current_school_level()
    assert target_level in displayed_level, (
        f"[실패] 학교급이 '{target_level}'로 변경되지 않았습니다. 현재: '{displayed_level}'"
    )

    logger.info("[검증] 변경된 학교급에 맞는 AI 생성 결과가 재생성되는지 확인합니다.")
    ai_result = behavior_page_with_students.verify_ai_generation_result(timeout=60)
    assert ai_result is not None and len(ai_result.strip()) > 5, \
        "AI 생성 결과가 재생성되지 않았습니다."

    logger.info(f"[테스트 완료] TB-006-B 성공! 학교급: {displayed_level}")


# =========================================================
# [TB-007]
# =========================================================
def test_search_student_by_last_name(behavior_page_with_students):
    """
    시나리오: 학생 추가 후 성(姓)으로 검색하면 해당 학생만 표시된다.
    """
    logger.info("[테스트 시작] TB-007: 학생 이름 검색 검증")

    WebDriverWait(behavior_page_with_students.driver, 10).until(
        lambda d: len(d.find_elements(*behavior_page_with_students.STUDENT_NAME_CELLS)) > 0
    )
    all_names = behavior_page_with_students.get_visible_student_names()
    total_before = len(all_names)
    logger.info(f"[확인] 전체 학생 수: {total_before}명")

    search_keyword = "이"
    logger.info(f"[액션] '{search_keyword}'로 검색합니다.")
    behavior_page_with_students.search_student(search_keyword)

    result_names = behavior_page_with_students.get_visible_student_names()
    logger.info(f"[확인] 검색 결과: {result_names}")

    assert len(result_names) > 0, f"[실패] '{search_keyword}' 검색 결과가 없습니다."
    assert len(result_names) < total_before, (
        f"[실패] 검색 필터링이 안 됐습니다. 전체 {total_before}명 그대로 표시됨"
    )
    for name in result_names:
        assert search_keyword in name, (
            f"[실패] 검색어 '{search_keyword}'가 포함되지 않은 학생이 결과에 있습니다: '{name}'"
        )
    logger.info(f"[테스트 완료] TB-007 성(姓) 검색 성공! 결과: {result_names}")


def test_search_student_by_full_name(behavior_page_with_students):
    """
    시나리오: 이름 전체로 검색하면 해당 학생 1명만 표시된다.
    """
    logger.info("[테스트 시작] TB-007: 학생 이름 전체 검색 검증")

    search_keyword = "홍길동"
    logger.info(f"[액션] '{search_keyword}'으로 검색합니다.")
    behavior_page_with_students.search_student(search_keyword)

    result_names = behavior_page_with_students.get_visible_student_names()
    logger.info(f"[확인] 검색 결과: {result_names}")

    assert len(result_names) == 1, (
        f"[실패] '{search_keyword}' 검색 결과가 1명이어야 하는데 {len(result_names)}명입니다: {result_names}"
    )
    assert search_keyword[0] in result_names[0], (
        f"[실패] '{search_keyword}' 학생이 검색 결과에 없습니다. 결과: {result_names}"
    )
    logger.info(f"[테스트 완료] TB-007 이름 전체 검색 성공! 결과: {result_names}")


def test_search_student_no_result(behavior_page_with_students):
    """
    시나리오: 존재하지 않는 이름으로 검색하면 결과가 없다.
    """
    logger.info("[테스트 시작] TB-007: 검색 결과 없음 검증")

    search_keyword = "없는이름xyz"
    logger.info(f"[액션] 존재하지 않는 '{search_keyword}'으로 검색합니다.")
    behavior_page_with_students.search_student(search_keyword)

    result_names = behavior_page_with_students.get_visible_student_names()
    assert len(result_names) == 0, (
        f"[실패] 없는 이름인데 검색 결과가 있습니다: {result_names}"
    )
    logger.info("[테스트 완료] TB-007 검색 결과 없음 검증 성공!")


# =========================================================
# [TB-008]
# =========================================================
def test_reset_input_history(behavior_page_with_students):
    """
    시나리오: 입력 내역 초기화 버튼 클릭 → 초기화하기 확인 →
              초기 입력 화면으로 돌아가고 다음으로 버튼이 비활성 상태인지 검증한다.
    """
    logger.info("[테스트 시작] TB-008: 입력 내역 초기화 검증")

    logger.info("[액션] 입력 내역 초기화 버튼을 클릭합니다.")
    behavior_page_with_students.click_reset_button()

    logger.info("[액션] 초기화하기 버튼을 클릭합니다.")
    behavior_page_with_students.click_reset_confirm_button()

    logger.info("[대기] 초기 입력 화면이 나타날 때까지 대기합니다.")
    WebDriverWait(behavior_page_with_students.driver, 10).until(
        lambda d: "수업 관련 정보를 입력해주세요." in d.page_source
    )

    logger.info("[검증] 초기 입력 화면으로 이동했는지 확인합니다.")
    assert behavior_page_with_students.is_initial_input_screen_displayed(), (
        "[실패] 초기 입력 화면으로 돌아가지 않았습니다."
    )

    logger.info("[검증] 다음으로 버튼이 비활성 상태인지 확인합니다.")
    assert behavior_page_with_students.is_next_button_disabled(), (
        "[실패] 다음으로 버튼이 활성화되어 있습니다."
    )

    logger.info("[테스트 완료] TB-008 초기화 성공!")


def test_reset_input_history_cancel(behavior_page_with_students):
    """
    시나리오: 입력 내역 초기화 팝업에서 취소를 누르면
              기존 입력 데이터와 화면이 그대로 유지되는지 검증한다.
    """
    logger.info("[테스트 시작] TB-008: 입력 내역 초기화 취소 검증")

    initial_count = behavior_page_with_students.get_student_count_text()
    logger.info(f"[확인] 초기 학생 수: {initial_count}")

    assert initial_count != "총 0명", (
        "[실패] 테스트를 위한 학생 데이터가 존재하지 않습니다."
    )

    logger.info("[액션] 입력 내역 초기화 버튼을 클릭합니다.")
    behavior_page_with_students.click_reset_button()

    logger.info("[액션] 초기화 팝업에서 취소 버튼을 클릭합니다.")
    behavior_page_with_students.click_reset_cancel_button()

    WebDriverWait(behavior_page_with_students.driver, 5).until(
        lambda d: "학생 정보 입력 및 생성" in d.page_source
    )

    logger.info("[검증] 학생 데이터가 유지되는지 확인합니다.")
    current_count = behavior_page_with_students.get_student_count_text()
    assert current_count == initial_count, (
        f"[실패] 취소 후 학생 데이터가 변경되었습니다. (기존: {initial_count}, 현재: {current_count})"
    )

    logger.info("[검증] 현재 화면이 유지되는지 확인합니다.")
    assert "학생 정보 입력 및 생성" in behavior_page_with_students.driver.page_source, (
        "[실패] 기존 화면이 유지되지 않았습니다."
    )

    logger.info(f"[테스트 완료] TB-008 초기화 취소 성공! 학생 수 유지: {current_count}")

#[TB-009]---------------------------------------------------------------------------------------------------
def test_change_activity_keyword_and_regenerate(behavior_page_with_students):
    """
    시나리오: 기존 학생의 활동 키워드를 변경하면 AI 생성 결과가 새로 생성된다.
    """
    logger.info("[테스트 시작] TB-009: 활동 키워드 변경 후 AI 재생성 검증")

    WebDriverWait(behavior_page_with_students.driver, 10).until(
        lambda d: behavior_page_with_students.get_total_student_count_in_table() > 0
    )

    # 재생성 전 결과 저장
    before_result = behavior_page_with_students.get_current_ai_result(index=0)
    logger.info(f"[확인] 변경 전 AI 결과: {before_result[:30]}...")

    logger.info("[액션] 첫 번째 학생의 키워드를 변경합니다.")
    behavior_page_with_students.change_activity_keywords(
        remove_keywords=["예의 바르고 배려심 있음", "책임감 있게 역할 수행", "규칙과 약속을 잘 지킴"],
        add_keywords=["성실하고 꾸준한 태도", "긍정적인 마음가짐", "차분하고 침착함"]
    )

    logger.info("[검증] AI 결과가 재생성되는지 확인합니다.")
    ai_result = behavior_page_with_students.verify_ai_generation_result(timeout=60)
    assert ai_result is not None and len(ai_result.strip()) > 5, \
        "[실패] AI 결과가 재생성되지 않았습니다."
    assert ai_result != before_result, \
        "[실패] 키워드 변경 후 AI 결과가 이전과 동일합니다."

    logger.info("[테스트 완료] TB-009 성공!")


# =========================================================
# [TB-010]
# =========================================================
def test_select_all_students(behavior_page_with_students):
    """
    시나리오: 전체선택 체크박스 클릭 시 모든 학생이 선택되는지 검증한다.
    """
    logger.info("[테스트 시작] TB-010-A: 전체선택 체크박스 검증")

    WebDriverWait(behavior_page_with_students.driver, 10).until(
        lambda d: behavior_page_with_students.get_total_student_count_in_table() > 0
    )
    total = behavior_page_with_students.get_total_student_count_in_table()
    logger.info(f"[확인] 전체 학생 수: {total}명")

    logger.info("[액션] 전체선택 체크박스를 클릭합니다.")
    behavior_page_with_students.click_select_all_checkbox()

    checked = behavior_page_with_students.get_checked_student_count()
    logger.info(f"[확인] 선택된 학생 수: {checked}명")

    assert checked == total, (
        f"[실패] 전체선택 후 선택된 학생 수({checked})가 전체 학생 수({total})와 다릅니다."
    )
    logger.info(f"[테스트 완료] TB-010-A 성공! 전체 {total}명 선택됨")


def test_select_individual_student(behavior_page_with_students):
    """
    시나리오: 임의의 학생 체크박스를 선택하면 해당 학생만 선택되는지 검증한다.
    """
    logger.info("[테스트 시작] TB-010-B: 개별 학생 선택 검증")

    WebDriverWait(behavior_page_with_students.driver, 10).until(
        lambda d: behavior_page_with_students.get_total_student_count_in_table() > 0
    )

    logger.info("[액션] 첫 번째 학생 체크박스를 클릭합니다.")
    behavior_page_with_students.click_student_checkbox_by_index(0)

    checked = behavior_page_with_students.get_checked_student_count()
    logger.info(f"[확인] 선택된 학생 수: {checked}명")

    assert checked == 1, (
        f"[실패] 개별 선택 후 선택된 학생 수가 1명이어야 하는데 {checked}명입니다."
    )
    assert not behavior_page_with_students.is_select_all_checked(), (
        "[실패] 개별 학생만 선택했는데 전체선택 체크박스가 체크되어 있습니다."
    )
    logger.info("[테스트 완료] TB-010-B 성공! 개별 학생 1명만 선택됨")


def test_select_all_then_deselect(behavior_page_with_students):
    """
    시나리오: 전체선택 후 다시 전체선택 클릭 시 전체 해제되는지 검증한다.
    """
    logger.info("[테스트 시작] TB-010-C: 전체선택 해제 검증")

    WebDriverWait(behavior_page_with_students.driver, 10).until(
        lambda d: behavior_page_with_students.get_total_student_count_in_table() > 0
    )

    logger.info("[액션] 전체선택 체크박스를 클릭합니다.")
    behavior_page_with_students.click_select_all_checkbox()
    assert behavior_page_with_students.get_checked_student_count() > 0, "[실패] 전체선택이 안 됐습니다."

    logger.info("[액션] 전체선택 체크박스를 다시 클릭해 전체 해제합니다.")
    behavior_page_with_students.click_select_all_checkbox()

    checked = behavior_page_with_students.get_checked_student_count()
    assert checked == 0, (
        f"[실패] 전체 해제 후 선택된 학생이 {checked}명 남아있습니다."
    )
    logger.info("[테스트 완료] TB-010-C 성공! 전체 선택 해제됨")

    #[TB-011]---------------------------------------------------------------------------------------------------
def test_delete_selected_students(behavior_page_with_students):
    """
    시나리오: 학생 선택 후 항목 삭제 버튼 클릭 시 해당 학생이 삭제되는지 검증한다.
    """
    logger.info("[테스트 시작] TB-011: 항목 삭제 검증")

    from selenium.webdriver.support.ui import WebDriverWait

    WebDriverWait(behavior_page_with_students.driver, 10).until(
        lambda d: behavior_page_with_students.get_total_student_count_in_table() > 0
    )
    total_before = behavior_page_with_students.get_total_student_count_in_table()
    logger.info(f"[확인] 삭제 전 학생 수: {total_before}명")

    logger.info("[액션] 첫 번째 학생을 선택합니다.")
    behavior_page_with_students.click_student_checkbox_by_index(0)

    logger.info("[검증] 삭제 버튼이 나타나는지 확인합니다.")
    assert behavior_page_with_students.is_delete_button_visible(), \
        "[실패] 학생 선택 후 삭제 버튼이 나타나지 않았습니다."

    logger.info("[액션] 항목 삭제 버튼을 클릭합니다.")
    behavior_page_with_students.click_delete_button()

    logger.info("[검증] 학생이 삭제됐는지 확인합니다.")
    WebDriverWait(behavior_page_with_students.driver, 10).until(
        lambda d: behavior_page_with_students.get_total_student_count_in_table() < total_before
    )
    total_after = behavior_page_with_students.get_total_student_count_in_table()
    assert total_after == total_before - 1, (
        f"[실패] 삭제 후 학생 수가 {total_before - 1}명이어야 하는데 {total_after}명입니다."
    )
    logger.info(f"[테스트 완료] TB-011 성공! {total_before}명 → {total_after}명")


#[TB-012]---------------------------------------------------------------------------------------------------
def test_regenerate_ai_result(behavior_page_with_students):
    """
    시나리오: 학생 선택 후 결과 다시 생성 버튼 클릭 시 AI 결과가 재생성되는지 검증한다.
    """
    logger.info("[테스트 시작] TB-012: 결과 다시 생성 검증")   

    WebDriverWait(behavior_page_with_students.driver, 10).until(
        lambda d: behavior_page_with_students.get_total_student_count_in_table() > 0
    )

    # 재생성 전 첫 번째 학생 AI 결과 저장
    cells = behavior_page_with_students.driver.find_elements(
        *behavior_page_with_students.AI_RESULT_CELL
    )
    before_result = cells[0].text.strip() if cells else ""
    logger.info(f"[확인] 재생성 전 AI 결과: {before_result[:30]}...")

    logger.info("[액션] 첫 번째 학생을 선택합니다.")
    behavior_page_with_students.click_student_checkbox_by_index(0)

    logger.info("[검증] 결과 다시 생성 버튼이 나타나는지 확인합니다.")
    assert behavior_page_with_students.is_regenerate_button_visible(), \
        "[실패] 학생 선택 후 결과 다시 생성 버튼이 나타나지 않았습니다."

    logger.info("[액션] 결과 다시 생성 버튼을 클릭합니다.")
    behavior_page_with_students.click_regenerate_button()

    logger.info("[검증] AI 결과가 재생성되는지 확인합니다.")
    ai_result = behavior_page_with_students.verify_ai_generation_result(timeout=60)
    assert ai_result is not None and len(ai_result.strip()) > 5, \
        "[실패] AI 결과가 재생성되지 않았습니다."
    assert ai_result != before_result, \
        "[실패] AI 결과가 재생성 전과 동일합니다."

    logger.info(f"[테스트 완료] TB-012 성공!")


#[TB-013]---------------------------------------------------------------------------------------------------
def test_deselect_students(behavior_page_with_students):
    """
    시나리오: 학생 선택 후 선택 취소 버튼 클릭 시 선택이 해제되는지 검증한다.
    """
    logger.info("[테스트 시작] TB-013: 선택 취소 검증")

    from selenium.webdriver.support.ui import WebDriverWait

    WebDriverWait(behavior_page_with_students.driver, 10).until(
        lambda d: behavior_page_with_students.get_total_student_count_in_table() > 0
    )

    logger.info("[액션] 전체 학생을 선택합니다.")
    behavior_page_with_students.click_select_all_checkbox()
    assert behavior_page_with_students.get_checked_student_count() > 0, \
        "[실패] 전체선택이 안 됐습니다."

    logger.info("[검증] 선택 취소 버튼이 나타나는지 확인합니다.")
    assert behavior_page_with_students.is_deselect_button_visible(), \
        "[실패] 학생 선택 후 선택 취소 버튼이 나타나지 않았습니다."

    logger.info("[액션] 선택 취소 버튼을 클릭합니다.")
    behavior_page_with_students.click_deselect_button()

    logger.info("[검증] 선택이 해제됐는지 확인합니다.")
    WebDriverWait(behavior_page_with_students.driver, 5).until(
        lambda d: behavior_page_with_students.get_checked_student_count() == 0
    )
    checked = behavior_page_with_students.get_checked_student_count()
    assert checked == 0, (
        f"[실패] 선택 취소 후 {checked}명이 아직 선택되어 있습니다."
    )
    logger.info("[테스트 완료] TB-013 성공! 전체 선택 취소됨")


#[TB-014]---------------------------------------------------------------------------------------------------
def test_navigate_to_tool_list(behavior_page_with_students):
    """
    시나리오: 도구 목록 breadcrumb 링크 클릭 시 도구 목록 페이지로 이동하는지 검증한다.
    """
    logger.info("[테스트 시작] TB-014: 도구 목록으로 돌아가기 검증")

    logger.info("[액션] 도구 목록 breadcrumb 링크를 클릭합니다.")
    behavior_page_with_students.click_tool_list_link()

    logger.info("[검증] 도구 목록 페이지로 이동했는지 확인합니다.")
    assert behavior_page_with_students.is_on_tool_list_page(), \
        "[실패] 도구 목록 페이지로 이동하지 않았습니다."

    logger.info("[테스트 완료] TB-014 성공! 도구 목록 페이지로 이동함")