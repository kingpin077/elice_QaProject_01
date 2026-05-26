# -*- coding: utf-8 -*-
import logging
import os
import time

from selenium.webdriver.support import expected_conditions as EC

logger = logging.getLogger(__name__)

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

    '''# 1. 엑셀 업로드로 학생 데이터 세팅
    file_path = os.path.abspath("test_upload_file/학생 데이터.xlsx")
    before_text = behavior_page.get_student_count_text()
    behavior_page.upload_student_excel(file_path)
    behavior_page.verify_students_uploaded(["김지성", "홍길동"], before_text)

    # 2. 모든 학생의 AI 생성 완료될 때까지 대기
    behavior_page.verify_ai_generation_result(timeout=120)'''

    # 3. 생성 결과 받기 버튼 클릭 및 다운로드 검증
    behavior_page.click_generate_result()
    file_name = behavior_page.verify_result_file_downloaded(download_dir)

    logger.info(f"[테스트 완료] TB-005 성공! 다운로드된 파일: {file_name}")