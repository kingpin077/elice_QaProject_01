# -*- coding: utf-8 -*-
import logging
import os
import time

import pytest
from selenium.webdriver.support import expected_conditions as EC

from pages.tool_behavior_page import ToolBehaviorPage

logger = logging.getLogger(__name__)

@pytest.fixture
def behavior_page(logged_in_driver, base_url):
    """행동특성 페이지 진입까지 완료된 페이지 객체를 반환합니다."""
    page = ToolBehaviorPage(logged_in_driver, base_url)
    page.navigate_to_tool_behavior_page()
    return page

#[TB-001]-----------------------------------------------------------------------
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

#[TB-002]--------------------------------------------------------------
def test_student_record_generation_flow(behavior_page):
    """
    시나리오: 학생을 새로 추가하고, 팝업창에서 아코디언을 열어 키워드를 선택한 뒤, AI 종합의견 결과를 최종 검증한다.
    """
    logger.info("[테스트 시작] TB-002: 학생 등록 및 AI 생성 시나리오를 시작합니다.")

    logger.info("[액션] 대상 학생을 추가하고 이름을 입력합니다.")
    behavior_page.add_new_student("이춘향")

    logger.info("[액션] 활동 키워드 팝업을 열어 대분류를 펼치고 키워드를 선택합니다.")
    behavior_page.select_activity_keywords([
        "예의 바르고 배려심 있음",
        "책임감 있게 역할 수행",
        "규칙과 약속을 잘 지킴"
    ])

    logger.info("[검증] AI 종합의견이 정상적으로 생성되는지 확인합니다.")
    ai_result = behavior_page.verify_ai_generation_result(timeout=60)
    
    assert ai_result is not None, "AI 생성 결과가 정상적으로 도출되지 않았습니다."
    assert ai_result != "-", "AI 생성 결과가 여전히 기본 대시('-') 상태에 머물러 있습니다."
    assert len(ai_result.strip()) > 5, "AI 생성 결과 문장이 너무 짧거나 비어있습니다."
    
    logger.info("[테스트 완료] TB-002 성공!")

#[TB-003]---------------------------------------------------------------------------------------------------
def test_add_student_blocked_without_keyword(behavior_page):
    """
    시나리오: 이름만 입력된 학생이 있을 때 학생 추가 버튼을 3번 눌러도 추가가 안 됨을 검증한다.
    """
    logger.info("[테스트 시작] TB-003: 키워드 미선택 시 학생 추가 차단 검증")

    add_btn = behavior_page.wait.until(
        EC.element_to_be_clickable(behavior_page.ADD_STUDENT_BUTTON)
    )
    add_btn.click()
    logger.info("[액션] 학생 추가 버튼을 클릭해 입력 행을 열었습니다.")

    logger.info("[액션] 이름만 입력하고 키워드는 선택하지 않습니다.")
    behavior_page.add_new_student("박지성")

    logger.info("[액션] 학생 추가 버튼을 3번 클릭합니다.")
    before_text, after_text = behavior_page.try_add_student_without_keyword(try_count=3)

    assert before_text == after_text, (
        f"[실패] 학생이 추가되면 안 되는데 {before_text} → {after_text}로 변경되었습니다."
    )
    logger.info(f"[테스트 완료] TB-003 성공! 학생 수 변화 없음 ({before_text} 유지)")

#[TB-004]---------------------------------------------------------------------------------------------------
def test_upload_student_excel(behavior_page):
    """
    시나리오: 학생 정보 엑셀 파일을 업로드하여 학생 목록에 추가되는지 검증한다.
    """
    logger.info("[테스트 시작] TB-004: 학생 정보 엑셀 업로드 검증")

    file_path = os.path.abspath("test_upload_file/학생 데이터.xlsx")
    logger.info(f"[확인] 업로드할 파일 경로: {file_path}")

    before_text = behavior_page.get_student_count_text()
    logger.info(f"[확인] 업로드 전 학생 수: {before_text}")

    behavior_page.upload_student_excel(file_path)
    behavior_page.verify_students_uploaded(["김지성", "홍길동"], before_text)

    logger.info(f"[테스트 완료] TB-004 성공! {before_text} → {behavior_page.get_student_count_text()}")

#[TB-005]---------------------------------------------------------------------------------------------------
def test_download_generation_result(behavior_page):
    """
    시나리오: 생성 결과 받기 버튼을 클릭하여 xlsx 파일이 다운로드되는지 검증한다.
    """
    logger.info("[테스트 시작] TB-005: 생성 결과 받기 다운로드 검증")

    download_dir = os.path.abspath("test_results_file")

    # 생성 결과 받기 버튼 클릭 및 다운로드 검증
    behavior_page.click_generate_result()
    file_name = behavior_page.verify_result_file_downloaded(download_dir)

    logger.info(f"[테스트 완료] TB-005 성공! 다운로드된 파일: {file_name}")

#[TB-006]---------------------------------------------------------------------------------------------------
def test_change_school_level_via_icon(behavior_page):
    """
    시나리오: 학교급 옆 연필 아이콘 클릭 → 수업 정보 입력 탭으로 이동 → 학교급 변경 →
              다음으로 버튼 클릭 → 수정하기 팝업 확인 → AI 생성 결과 재생성 검증
    """
    logger.info("[테스트 시작] TB-006-A: 연필 아이콘으로 학교급 변경 검증")
 
    logger.info("[액션] 연필 아이콘을 클릭해 수업 정보 입력 탭으로 이동합니다.")
    behavior_page.click_edit_school_level_icon()
 
    target_level = "중학교"
    logger.info(f"[액션] 학교급을 '{target_level}'로 변경합니다.")
    behavior_page.select_school_level(target_level)
 
    logger.info("[액션] '다음으로' 버튼을 클릭합니다.")
    behavior_page.click_next()
 
    logger.info("[액션] 수정하기 팝업에서 '수정하기'를 클릭합니다.")
    behavior_page.confirm_modify_popup()
 
    logger.info("[검증] 학교급이 변경되었는지 확인합니다.")
    displayed_level = behavior_page.get_current_school_level()
    assert target_level in displayed_level, (
        f"[실패] 학교급이 '{target_level}'로 변경되지 않았습니다. 현재: '{displayed_level}'"
    )
 
    logger.info("[검증] 변경된 학교급에 맞는 AI 생성 결과가 재생성되는지 확인합니다.")
    ai_result = behavior_page.verify_ai_generation_result(timeout=60)
    assert ai_result is not None and len(ai_result.strip()) > 5, \
        "AI 생성 결과가 재생성되지 않았습니다."
 
    logger.info(f"[테스트 완료] TB-006-A 성공! 학교급: {displayed_level}")
 
 
def test_change_school_level_via_tab(behavior_page):
    """
    시나리오: 수업 정보 입력 탭 직접 클릭 → 학교급 변경 → 다음으로 버튼 클릭 →
              수정하기 팝업 확인 → AI 생성 결과 재생성 검증
    """
    logger.info("[테스트 시작] TB-006-B: 수업 정보 입력 탭 직접 클릭으로 학교급 변경 검증")
 
    logger.info("[액션] 수업 정보 입력 탭을 직접 클릭합니다.")
    behavior_page.click_lesson_info_tab()
 
    target_level = "고등학교"
    logger.info(f"[액션] 학교급을 '{target_level}'로 변경합니다.")
    behavior_page.select_school_level(target_level)
 
    logger.info("[액션] '다음으로' 버튼을 클릭합니다.")
    behavior_page.click_next()
 
    logger.info("[액션] 수정하기 팝업에서 '수정하기'를 클릭합니다.")
    behavior_page.confirm_modify_popup()
 
    logger.info("[검증] 학교급이 변경되었는지 확인합니다.")
    displayed_level = behavior_page.get_current_school_level()
    assert target_level in displayed_level, (
        f"[실패] 학교급이 '{target_level}'로 변경되지 않았습니다. 현재: '{displayed_level}'"
    )
 
    logger.info("[검증] 변경된 학교급에 맞는 AI 생성 결과가 재생성되는지 확인합니다.")
    ai_result = behavior_page.verify_ai_generation_result(timeout=60)
    assert ai_result is not None and len(ai_result.strip()) > 5, \
        "AI 생성 결과가 재생성되지 않았습니다."
 
    logger.info(f"[테스트 완료] TB-006-B 성공! 학교급: {displayed_level}")
 
#[TB-007]---------------------------------------------------------------------------------------------------
def test_search_student_by_last_name(behavior_page):
    """
    시나리오: 학생 추가 후 성(姓)으로 검색하면 해당 학생만 표시된다.
    """
    logger.info("[테스트 시작] TB-007: 학생 이름 검색 검증")
 
    logger.info("[액션] 검색 전 전체 학생 수를 확인합니다.")
    all_names = behavior_page.get_visible_student_names()  # wait 포함된 메서드 사용
    total_before = len(all_names)
    logger.info(f"[확인] 전체 학생 수: {total_before}명")
 
    search_keyword = "이"
    logger.info(f"[액션] '{search_keyword}'로 검색합니다.")
    behavior_page.search_student(search_keyword)
 
    logger.info("[검증] 검색 결과에 키워드가 포함된 학생만 표시되는지 확인합니다.")
    result_names = behavior_page.get_visible_student_names()
    logger.info(f"[확인] 검색 결과: {result_names}")
 
    # 기존 for 루프 검증 부분을 이걸로 교체
    assert len(result_names) > 0, f"[실패] '{search_keyword}' 검색 결과가 없습니다."
    assert len(result_names) < total_before, (
        f"[실패] 검색 필터링이 안 됐습니다. 전체 {total_before}명 그대로 표시됨"
    )
    for name in result_names:
        assert search_keyword in name, (
            f"[실패] 검색어 '{search_keyword}'가 포함되지 않은 학생이 결과에 있습니다: '{name}'"
        )
    logger.info(f"[테스트 완료] TB-007 성(姓) 검색 성공! 결과: {result_names}")
 
 
def test_search_student_by_full_name(behavior_page):
    """
    시나리오: 학생 추가 후 이름 전체로 검색하면 해당 학생만 표시된다.
    """
    logger.info("[테스트 시작] TB-007: 학생 이름 전체 검색 검증")
 
    search_keyword = "홍길동"
    logger.info(f"[액션] '{search_keyword}'으로 검색합니다.")
    behavior_page.search_student(search_keyword)
 
    logger.info("[검증] 검색 결과에 해당 학생이 표시되는지 확인합니다.")
    result_names = behavior_page.get_visible_student_names()
    logger.info(f"[확인] 검색 결과: {result_names}")
 
    assert len(result_names) > 0, f"[실패] '{search_keyword}' 검색 결과가 없습니다."
    # 마스킹된 이름이므로 성(첫 글자)만 포함됐는지 검증
    assert len(result_names) == 1, (
        f"[실패] '{search_keyword}' 검색 결과가 1명이어야 하는데 {len(result_names)}명입니다: {result_names}"
    )
    assert search_keyword[0] in result_names[0], (
        f"[실패] '{search_keyword}' 학생이 검색 결과에 없습니다. 결과: {result_names}"
    )
 
    logger.info(f"[테스트 완료] TB-007 이름 전체 검색 성공! 결과: {result_names}")
 
 
def test_search_student_no_result(behavior_page):
    """
    시나리오: 존재하지 않는 이름으로 검색하면 결과가 없다.
    """
    logger.info("[테스트 시작] TB-007: 검색 결과 없음 검증")
 
    search_keyword = "없는이름xyz"
    logger.info(f"[액션] 존재하지 않는 '{search_keyword}'으로 검색합니다.")
    behavior_page.search_student(search_keyword)
 
    logger.info("[검증] 검색 결과가 없는지 확인합니다.")
    result_names = behavior_page.get_visible_student_names()
 
    assert len(result_names) == 0, (
        f"[실패] 없는 이름인데 검색 결과가 있습니다: {result_names}"
    )
 
    logger.info("[테스트 완료] TB-007 검색 결과 없음 검증 성공!")

