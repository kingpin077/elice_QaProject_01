# -*- coding: utf-8 -*-
import time

from pages.tool_behavior_page import ToolBehaviorPage
from selenium.webdriver.support import expected_conditions as EC


#[TB-001]-----------------------------------------------------------------------
def test_select_school_level(logged_in_driver, base_url):
    
    """
    시나리오: 도구 목록에서 '행동특성' 진입 후, 학교급을 골라 다음 단계로 이동한다.
    """
    # 1. 행동특성 페이지 객체 생성 (배달통(driver)과 주소(base_url)를 넘겨줍니다)
    tool_behavior_page = ToolBehaviorPage(logged_in_driver, base_url)

    # 2. 메인 화면에서 도구 목록을 거쳐 행동특성 페이지까지 알아서 진입하도록 명령!
    print("\n[테스트 시작] 행동특성 및 종합의견 페이지로 이동합니다.")
    # TB-001에서 학생 정보 입력 화면까지 이동한 상태를 그대로 이어받습니다.
    tool_behavior_page.navigate_to_tool_behavior_page()

    # 3. 원하는 학교급 값을 인자로 넣어줍니다. 
    # ('초등학교', '중학교', '고등학교' 중 원하는 값을 바꾸어 넣어가며 테스트할 수 있습니다!)
    target_level = "고등학교"
    print(f"[액션] 학교급을 '{target_level}'로 선택합니다.")
    tool_behavior_page.select_school_level(target_level)

    # 4. 다음으로 버튼 클릭
    print("[액션] '다음으로' 버튼을 클릭합니다.")
    tool_behavior_page.click_next()

    # 5. [선택 사항] 다음 페이지로 성공적으로 넘어갔는지 검증(Assertion)하는 한 줄
    # 다음 페이지에만 나타나는 고유한 글자나 URL이 있다면 여기에 검증 코드를 추가하면 완벽합니다.
    print("[테스트 완료] TB-001이 성공적으로 수행되었습니다.")

# [TB-002]--------------------------------------------------------------
def test_student_record_generation_flow(logged_in_driver, base_url):
    """ 시나리오: 학생을 새로 추가하고, 팝업창에서 아코디언을 열어 키워드를 선택한 뒤, AI 종합의견 결과를 최종 검증한다. """
    # 1. 페이지 객체 생성 및 앞선 단계 완료 후의 화면에서 시작
    tool_behavior_page = ToolBehaviorPage(logged_in_driver, base_url)
    
    # [연결 과정] TB-001의 상태를 이어받기 위해 페이지 진입 및 학교급 세팅을 먼저 수행합니다.
    print("\n[테스트 시작] TB-002: 학생 등록 및 AI 생성 시나리오를 시작합니다.")
    # TB-001에서 학생 정보 입력 화면까지 이동한 상태를 그대로 이어받습니다.
    tool_behavior_page.navigate_to_tool_behavior_page()
    # tool_behavior_page.select_school_level("고등학교")
    # tool_behavior_page.click_next()

    # 2. 대상 학생 추가 및 이름 입력 (우리가 수정한 인라인 저장까지 한 번에 완료!)
    print("\n[액션] 대상 학생을 추가하고 이름을 입력합니다.")
    student_name = "김은서"
    tool_behavior_page.add_new_student(student_name)

    # 3. 활동 키워드 팝업 열기 -> 4개 아코디언 순차 전개 -> 키워드 선택 및 팝업 저장
    print("\n[액션] 활동 키워드 팝업을 열어 대분류를 펼치고 키워드를 선택합니다.")
    # 실제 칩에 적힌 텍스트와 매칭될 샘플 키워드 리스트입니다.
    sample_keywords = [
        "예의 바르고 배려심 있음",
        "책임감 있게 역할 수행",
        "규칙과 약속을 잘 지킴"
    ]
    tool_behavior_page.select_activity_keywords(sample_keywords)

    # 4. AI 종합의견 생성 결과 최종 검증 (대시 '-' 상태에서 탈출할 때까지 최대 30초 대기)
    print("\n[검증] AI 종합의견이 정상적으로 생성되는지 실시간 추적합니다.")
    ai_result = tool_behavior_page.verify_ai_generation_result(timeout=30)
    
    # 5. 데이터가 유효한지 최종 확정하는 Assertion 구역
    assert ai_result is not None, "AI 생성 결과가 정상적으로 도출되지 않았습니다."
    assert ai_result != "-", "AI 생성 결과가 여전히 기본 대시('-') 상태에 머물러 있습니다."
    assert len(ai_result.strip()) > 5, "AI 생성 결과 문장이 너무 짧거나 비어있습니다."
    
    print(f"\n[테스트 완료] TB-002 성공! 최종 생성 문장:\n{ai_result}")

#[TB-003]---------------------------------------------------------------------------------------------------
def test_add_student_blocked_without_keyword(logged_in_driver, base_url):
    """
    시나리오: 이름만 입력된 학생이 있을 때 학생 추가 버튼을 3번 눌러도 추가가 안 됨을 검증한다.
    """
    tool_behavior_page = ToolBehaviorPage(logged_in_driver, base_url)

    print("\n[테스트 시작] TB-003: 키워드 미선택 시 학생 추가 차단 검증")
    tool_behavior_page.navigate_to_tool_behavior_page()

    add_btn = tool_behavior_page.wait.until(
        EC.element_to_be_clickable(tool_behavior_page.ADD_STUDENT_BUTTON)
    )
    add_btn.click()
    print("[액션] 학생 추가 버튼을 클릭해 입력 행을 열었습니다.")
    time.sleep(0.5)

    # 1. 이름만 입력하고 저장 (키워드는 선택 안 함)
    print("\n[액션] 이름만 입력하고 키워드는 선택하지 않습니다.")
    tool_behavior_page.add_new_student("홍길동")

    # 2. 학생 추가 버튼 3번 클릭 시도
    print("\n[액션] 학생 추가 버튼을 3번 클릭합니다.")
    before_text, after_text = tool_behavior_page.try_add_student_without_keyword(try_count=3)

    assert before_text == after_text, (
        f"[실패] 학생이 추가되면 안 되는데 {before_text} → {after_text}로 변경되었습니다."
    )
    print(f"\n[테스트 완료] TB-003 성공! 학생 수 변화 없음 ({before_text} 유지)")
    