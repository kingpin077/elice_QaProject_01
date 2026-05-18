# -*- coding: utf-8 -*-
from pages.tool_behavior_page import ToolBehaviorPage


#[TB-001]-----------------------------------------------------------------------
def test_select_school_level(logged_in_driver, base_url):
    
    """
    시나리오: 도구 목록에서 '행동특성' 진입 후, 학교급을 골라 다음 단계로 이동한다.
    """
    # 1. 행동특성 페이지 객체 생성 (배달통(driver)과 주소(base_url)를 넘겨줍니다)
    tool_behavior_page = ToolBehaviorPage(logged_in_driver, base_url)

    # 2. 메인 화면에서 도구 목록을 거쳐 행동특성 페이지까지 알아서 진입하도록 명령!
    print("\n[테스트 시작] 행동특성 및 종합의견 페이지로 이동합니다.")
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