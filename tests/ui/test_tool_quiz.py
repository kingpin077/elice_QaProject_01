# -*- coding: utf-8 -*-
"""
AI 도구 (퀴즈 생성) 기능에 대한 UI 시나리오 테스트 스크립트.
TQ-001 ~ TQ-009
"""

import os
import time
import allure
import logging
from pages.tool_page import ToolPage
from pages.tool_quiz_page import ToolQuizPage

logger = logging.getLogger(__name__)

FIXED_TOPIC = "조선시대 정치 제도"
SCREENSHOT_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "screenshots", "Test_Question")


def save_screenshot(screenshot_bytes, filename):
    """스크린샷을 로컬 파일로 저장"""
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    filepath = os.path.join(SCREENSHOT_DIR, filename)
    with open(filepath, "wb") as f:
        f.write(screenshot_bytes)
    logger.info(f"스크린샷 저장: {filepath}")


# =========================================================
# TQ-001: 브레드크럼 이동
# =========================================================
@allure.feature("도구 기능")
@allure.story("퀴즈 생성 도구")
class TestToolBreadcrumb:
    """브레드크럼 네비게이션 검증"""

    @allure.title("[TQ-001] 퀴즈 생성 페이지 브레드크럼 '도구 목록' 클릭 이동 테스트")
    def test_tq001_breadcrumb_to_tools_list(self, logged_in_driver, base_url):
        """
        [TQ-001] 퀴즈 생성 페이지에서 브레드크럼의 '도구 목록'을 클릭하면
        도구 목록 페이지로 정상 이동되어야 한다.
        """
        quiz_page = ToolQuizPage(logged_in_driver, base_url)
        tool_page = ToolPage(logged_in_driver, base_url)

        quiz_page.open()
        time.sleep(3)

        quiz_page.click_breadcrumb_tools()
        time.sleep(3)

        assert tool_page.is_tools_page_loaded(), \
            "브레드크럼 클릭 후 도구 목록 페이지로 이동되지 않았습니다."

        current_url = logged_in_driver.current_url
        assert "/ai-helpy-chat/tools/" not in current_url, \
            f"퀴즈 도구 페이지에서 벗어나지 못했습니다. 현재 URL: {current_url}"

        logger.info(f"브레드크럼 클릭 후 이동된 URL: {current_url}")


# =========================================================
# TQ-002: 객관식 (단일 선택) 기본 생성
# =========================================================
@allure.feature("도구 기능")
@allure.story("퀴즈 생성 도구")
class TestToolMakeQuizSingle:
    """객관식(단일 선택) 유형으로 다양한 주제의 퀴즈 생성 결과 검증"""

    QUIZ_TYPE  = "객관식 (단일 선택)"
    DIFFICULTY = "중"
    TOPICS = [
        "조선시대 정치 제도",
        "태양계 행성의 특징",
        "소프트웨어 개발 방법론",
    ]

    @allure.title("[TQ-002] 객관식 퀴즈(단일 정답) 생성")
    @allure.description("""
    [테스트 목적]
    객관식(단일 선택) 유형으로 서로 다른 주제를 3회 반복 생성했을 때
    매 회 주제에 맞는 퀴즈가 정상 생성되는지 확인한다.

    [예상 결과]
    주제와 유형에 일치하는 문제가 나옴(객관식, 단일 정답)
    """)
    def test_tq002_single_choice_quiz_generation(self, logged_in_driver, base_url):
        quiz_page = ToolQuizPage(logged_in_driver, base_url)

        with allure.step("퀴즈 생성 페이지 접속"):
            quiz_page.open()

        with allure.step(f"[유형] '{self.QUIZ_TYPE}' 선택"):
            quiz_page.select_type(self.QUIZ_TYPE)

        with allure.step(f"[난이도] '{self.DIFFICULTY}' 선택"):
            quiz_page.select_difficulty(self.DIFFICULTY)

        for i, topic in enumerate(self.TOPICS, start=1):
            with allure.step(f"[{i}회] 주제 '{topic}' 입력 후 [다시 생성]"):
                quiz_page.clear_topic()
                quiz_page.enter_topic(topic)
                quiz_page.click_regenerate()
                result = quiz_page.wait_for_new_response()

            with allure.step(f"[{i}회] 결과 검증 및 스크린샷 저장"):
                screenshot = quiz_page.capture_screenshot()
                allure.attach(screenshot, name=f"[{i}회] {topic} 퀴즈 결과", attachment_type=allure.attachment_type.PNG)
                save_screenshot(screenshot, f"TQ_002_{i}.png")

            assert result, f"[실패] '{topic}' 주제로 퀴즈가 생성되지 않았습니다."
            logger.info(f"[{i}회] '{topic}' 주제 퀴즈 생성 완료")


# =========================================================
# TQ-003: 객관식 (복수 선택) 기본 생성
# =========================================================
@allure.feature("도구 기능")
@allure.story("퀴즈 생성 도구")
class TestToolMakeQuizMultiple:
    """객관식(복수 선택) 유형으로 다양한 주제의 퀴즈 생성 결과 검증"""

    QUIZ_TYPE  = "객관식 (복수 선택)"
    DIFFICULTY = "중"
    TOPICS = [
        "조선시대 정치 제도",
        "태양계 행성의 특징",
        "소프트웨어 개발 방법론",
    ]

    @allure.title("[TQ-003] 객관식 퀴즈(복수 정답) 생성")
    @allure.description("""
    [테스트 목적]
    객관식(복수 선택) 유형으로 서로 다른 주제를 3회 반복 생성했을 때
    매 회 주제에 맞는 퀴즈가 정상 생성되는지 확인한다.

    [예상 결과]
    주제와 유형에 일치하는 문제가 나옴(객관식, 복수 정답)
    """)
    def test_tq003_multiple_choice_quiz_generation(self, logged_in_driver, base_url):
        quiz_page = ToolQuizPage(logged_in_driver, base_url)

        with allure.step("퀴즈 생성 페이지 접속"):
            quiz_page.open()

        with allure.step(f"[유형] '{self.QUIZ_TYPE}' 선택"):
            quiz_page.select_type(self.QUIZ_TYPE)

        with allure.step(f"[난이도] '{self.DIFFICULTY}' 선택"):
            quiz_page.select_difficulty(self.DIFFICULTY)

        for i, topic in enumerate(self.TOPICS, start=1):
            with allure.step(f"[{i}회] 주제 '{topic}' 입력 후 [다시 생성]"):
                quiz_page.clear_topic()
                quiz_page.enter_topic(topic)
                quiz_page.click_regenerate()
                result = quiz_page.wait_for_new_response()

            with allure.step(f"[{i}회] 결과 검증 및 스크린샷 저장"):
                screenshot = quiz_page.capture_screenshot()
                allure.attach(screenshot, name=f"[{i}회] {topic} 퀴즈 결과", attachment_type=allure.attachment_type.PNG)
                save_screenshot(screenshot, f"TQ_003_{i}.png")

            assert result, f"[실패] '{topic}' 주제로 퀴즈가 생성되지 않았습니다."
            logger.info(f"[{i}회] '{topic}' 주제 퀴즈 생성 완료")


# =========================================================
# TQ-004: 주관식 기본 생성
# =========================================================
@allure.feature("도구 기능")
@allure.story("퀴즈 생성 도구")
class TestToolMakeQuizSubjective:
    """주관식 유형으로 다양한 주제의 퀴즈 생성 결과 검증"""

    QUIZ_TYPE  = "주관식"
    DIFFICULTY = "중"
    TOPICS = [
        "조선시대 정치 제도",
        "태양계 행성의 특징",
        "소프트웨어 개발 방법론",
    ]

    @allure.title("[TQ-004] 주관식 퀴즈 생성")
    @allure.description("""
    [테스트 목적]
    주관식 유형으로 서로 다른 주제를 3회 반복 생성했을 때
    매 회 주제에 맞는 퀴즈가 정상 생성되는지 확인한다.

    [예상 결과]
    주제와 유형에 일치하는 문제가 나옴(주관식)
    """)
    def test_tq004_subjective_quiz_generation(self, logged_in_driver, base_url):
        quiz_page = ToolQuizPage(logged_in_driver, base_url)

        with allure.step("퀴즈 생성 페이지 접속"):
            quiz_page.open()

        with allure.step(f"[유형] '{self.QUIZ_TYPE}' 선택"):
            quiz_page.select_type(self.QUIZ_TYPE)

        with allure.step(f"[난이도] '{self.DIFFICULTY}' 선택"):
            quiz_page.select_difficulty(self.DIFFICULTY)

        for i, topic in enumerate(self.TOPICS, start=1):
            with allure.step(f"[{i}회] 주제 '{topic}' 입력 후 [다시 생성]"):
                quiz_page.clear_topic()
                quiz_page.enter_topic(topic)
                quiz_page.click_regenerate()
                result = quiz_page.wait_for_new_response()

            with allure.step(f"[{i}회] 결과 검증 및 스크린샷 저장"):
                screenshot = quiz_page.capture_screenshot()
                allure.attach(screenshot, name=f"[{i}회] {topic} 퀴즈 결과", attachment_type=allure.attachment_type.PNG)
                save_screenshot(screenshot, f"TQ_004_{i}.png")

            assert result, f"[실패] '{topic}' 주제로 퀴즈가 생성되지 않았습니다."
            logger.info(f"[{i}회] '{topic}' 주제 퀴즈 생성 완료")


# =========================================================
# TQ-005: 객관식 (단일 선택) 난이도별
# =========================================================
@allure.feature("도구 기능")
@allure.story("퀴즈 생성 도구")
class TestToolDifficultySingle:
    """난이도별 퀴즈 생성 결과 차이 검증 - 객관식(단일 선택)"""

    TQ_ID     = "TQ_005"
    QUIZ_TYPE = "객관식 (단일 선택)"

    @allure.title("[TQ-005] 퀴즈 난이도 테스트 (객관식/단일 정답)")
    @allure.description("""
    [테스트 목적]
    유형(객관식 단일 선택)과 주제를 고정한 상태에서 난이도(하/중/상)를
    순서대로 변경하며 퀴즈를 생성했을 때, 각 결과물의 어휘 수준·복잡도·
    선택지 구성이 서로 다르게 나타나는지 스크린샷으로 확인한다.

    [예상 결과]
    유형과 주제는 동일하나 난이도별로 문제의 어휘 수준, 복잡도,
    선택지 구성이 다른 객관식 단답형 문제가 생성된다.
    """)
    def test_tq005_difficulty_produces_different_questions(self, logged_in_driver, base_url):
        quiz_page = ToolQuizPage(logged_in_driver, base_url)

        with allure.step("퀴즈 생성 페이지 접속"):
            quiz_page.open()

        with allure.step("주제 입력칸 초기화"):
            quiz_page.clear_topic()

        with allure.step(f"[유형] '{self.QUIZ_TYPE}' 선택"):
            quiz_page.select_type(self.QUIZ_TYPE)

        with allure.step(f"[주제] '{FIXED_TOPIC}' 입력"):
            quiz_page.enter_topic(FIXED_TOPIC)

        with allure.step("난이도 '하' 선택 후 [다시 생성]"):
            quiz_page.select_difficulty("하")
            quiz_page.click_regenerate()

        with allure.step("'하' 난이도 퀴즈 생성 완료 대기 및 스크린샷 저장"):
            easy_result = quiz_page.wait_for_new_response()
            screenshot = quiz_page.capture_screenshot()
            allure.attach(screenshot, name="[하] 난이도 퀴즈 결과", attachment_type=allure.attachment_type.PNG)
            save_screenshot(screenshot, f"{self.TQ_ID}_E.png")

        assert easy_result, "[실패] '하' 난이도 퀴즈가 생성되지 않았습니다."

        with allure.step("난이도 '중' 선택 후 [다시 생성]"):
            quiz_page.select_difficulty("중")
            quiz_page.click_regenerate()

        with allure.step("'중' 난이도 퀴즈 생성 완료 대기 및 스크린샷 저장"):
            normal_result = quiz_page.wait_for_new_response()
            screenshot = quiz_page.capture_screenshot()
            allure.attach(screenshot, name="[중] 난이도 퀴즈 결과", attachment_type=allure.attachment_type.PNG)
            save_screenshot(screenshot, f"{self.TQ_ID}_M.png")

        assert normal_result, "[실패] '중' 난이도 퀴즈가 생성되지 않았습니다."

        with allure.step("난이도 '상' 선택 후 [다시 생성]"):
            quiz_page.select_difficulty("상")
            quiz_page.click_regenerate()

        with allure.step("'상' 난이도 퀴즈 생성 완료 대기 및 스크린샷 저장"):
            hard_result = quiz_page.wait_for_new_response()
            screenshot = quiz_page.capture_screenshot()
            allure.attach(screenshot, name="[상] 난이도 퀴즈 결과", attachment_type=allure.attachment_type.PNG)
            save_screenshot(screenshot, f"{self.TQ_ID}_H.png")

        assert hard_result, "[실패] '상' 난이도 퀴즈가 생성되지 않았습니다."


# =========================================================
# TQ-006: 객관식 (복수 선택) 난이도별
# =========================================================
@allure.feature("도구 기능")
@allure.story("퀴즈 생성 도구")
class TestToolDifficultyMultiple:
    """난이도별 퀴즈 생성 결과 차이 검증 - 객관식(복수 선택)"""

    TQ_ID     = "TQ_006"
    QUIZ_TYPE = "객관식 (복수 선택)"

    @allure.title("[TQ-006] 퀴즈 난이도 테스트 (객관식/복수 정답)")
    @allure.description("""
    [테스트 목적]
    유형(객관식 복수 선택)과 주제를 고정한 상태에서 난이도(하/중/상)를
    순서대로 변경하며 퀴즈를 생성했을 때, 각 결과물의 어휘 수준·복잡도·
    선택지 구성이 서로 다르게 나타나는지 스크린샷으로 확인한다.

    [예상 결과]
    유형과 주제는 동일하나 난이도별로 문제의 어휘 수준, 복잡도,
    선택지 구성이 다른 객관식 복수 정답형 문제가 생성된다.
    """)
    def test_tq006_difficulty_produces_different_questions(self, logged_in_driver, base_url):
        quiz_page = ToolQuizPage(logged_in_driver, base_url)

        with allure.step("퀴즈 생성 페이지 접속"):
            quiz_page.open()

        with allure.step("주제 입력칸 초기화"):
            quiz_page.clear_topic()

        with allure.step(f"[유형] '{self.QUIZ_TYPE}' 선택"):
            quiz_page.select_type(self.QUIZ_TYPE)

        with allure.step(f"[주제] '{FIXED_TOPIC}' 입력"):
            quiz_page.enter_topic(FIXED_TOPIC)

        with allure.step("난이도 '하' 선택 후 [다시 생성]"):
            quiz_page.select_difficulty("하")
            quiz_page.click_regenerate()

        with allure.step("'하' 난이도 퀴즈 생성 완료 대기 및 스크린샷 저장"):
            easy_result = quiz_page.wait_for_new_response()
            screenshot = quiz_page.capture_screenshot()
            allure.attach(screenshot, name="[하] 난이도 퀴즈 결과", attachment_type=allure.attachment_type.PNG)
            save_screenshot(screenshot, f"{self.TQ_ID}_E.png")

        assert easy_result, "[실패] '하' 난이도 퀴즈가 생성되지 않았습니다."

        with allure.step("난이도 '중' 선택 후 [다시 생성]"):
            quiz_page.select_difficulty("중")
            quiz_page.click_regenerate()

        with allure.step("'중' 난이도 퀴즈 생성 완료 대기 및 스크린샷 저장"):
            normal_result = quiz_page.wait_for_new_response()
            screenshot = quiz_page.capture_screenshot()
            allure.attach(screenshot, name="[중] 난이도 퀴즈 결과", attachment_type=allure.attachment_type.PNG)
            save_screenshot(screenshot, f"{self.TQ_ID}_M.png")

        assert normal_result, "[실패] '중' 난이도 퀴즈가 생성되지 않았습니다."

        with allure.step("난이도 '상' 선택 후 [다시 생성]"):
            quiz_page.select_difficulty("상")
            quiz_page.click_regenerate()

        with allure.step("'상' 난이도 퀴즈 생성 완료 대기 및 스크린샷 저장"):
            hard_result = quiz_page.wait_for_new_response()
            screenshot = quiz_page.capture_screenshot()
            allure.attach(screenshot, name="[상] 난이도 퀴즈 결과", attachment_type=allure.attachment_type.PNG)
            save_screenshot(screenshot, f"{self.TQ_ID}_H.png")

        assert hard_result, "[실패] '상' 난이도 퀴즈가 생성되지 않았습니다."


# =========================================================
# TQ-007: 주관식 난이도별
# =========================================================
@allure.feature("도구 기능")
@allure.story("퀴즈 생성 도구")
class TestToolDifficultySubjective:
    """난이도별 퀴즈 생성 결과 차이 검증 - 주관식"""

    TQ_ID     = "TQ_007"
    QUIZ_TYPE = "주관식"

    @allure.title("[TQ-007] 퀴즈 난이도 테스트 (주관식)")
    @allure.description("""
    [테스트 목적]
    유형(주관식)과 주제를 고정한 상태에서 난이도(하/중/상)를
    순서대로 변경하며 퀴즈를 생성했을 때, 각 결과물의 어휘 수준·복잡도·
    문제 구성이 서로 다르게 나타나는지 스크린샷으로 확인한다.

    [예상 결과]
    유형과 주제는 동일하나 난이도별로 문제의 어휘 수준, 복잡도,
    문제 구성이 다른 주관식 문제가 생성된다.
    """)
    def test_tq007_difficulty_produces_different_questions(self, logged_in_driver, base_url):
        quiz_page = ToolQuizPage(logged_in_driver, base_url)

        with allure.step("퀴즈 생성 페이지 접속"):
            quiz_page.open()

        with allure.step("주제 입력칸 초기화"):
            quiz_page.clear_topic()

        with allure.step(f"[유형] '{self.QUIZ_TYPE}' 선택"):
            quiz_page.select_type(self.QUIZ_TYPE)

        with allure.step(f"[주제] '{FIXED_TOPIC}' 입력"):
            quiz_page.enter_topic(FIXED_TOPIC)

        with allure.step("난이도 '하' 선택 후 [다시 생성]"):
            quiz_page.select_difficulty("하")
            quiz_page.click_regenerate()

        with allure.step("'하' 난이도 퀴즈 생성 완료 대기 및 스크린샷 저장"):
            easy_result = quiz_page.wait_for_new_response()
            screenshot = quiz_page.capture_screenshot()
            allure.attach(screenshot, name="[하] 난이도 퀴즈 결과", attachment_type=allure.attachment_type.PNG)
            save_screenshot(screenshot, f"{self.TQ_ID}_E.png")

        assert easy_result, "[실패] '하' 난이도 퀴즈가 생성되지 않았습니다."

        with allure.step("난이도 '중' 선택 후 [다시 생성]"):
            quiz_page.select_difficulty("중")
            quiz_page.click_regenerate()

        with allure.step("'중' 난이도 퀴즈 생성 완료 대기 및 스크린샷 저장"):
            normal_result = quiz_page.wait_for_new_response()
            screenshot = quiz_page.capture_screenshot()
            allure.attach(screenshot, name="[중] 난이도 퀴즈 결과", attachment_type=allure.attachment_type.PNG)
            save_screenshot(screenshot, f"{self.TQ_ID}_M.png")

        assert normal_result, "[실패] '중' 난이도 퀴즈가 생성되지 않았습니다."

        with allure.step("난이도 '상' 선택 후 [다시 생성]"):
            quiz_page.select_difficulty("상")
            quiz_page.click_regenerate()

        with allure.step("'상' 난이도 퀴즈 생성 완료 대기 및 스크린샷 저장"):
            hard_result = quiz_page.wait_for_new_response()
            screenshot = quiz_page.capture_screenshot()
            allure.attach(screenshot, name="[상] 난이도 퀴즈 결과", attachment_type=allure.attachment_type.PNG)
            save_screenshot(screenshot, f"{self.TQ_ID}_H.png")

        assert hard_result, "[실패] '상' 난이도 퀴즈가 생성되지 않았습니다."


# =========================================================
# TQ-008, TQ-009: 생성 버튼 상태 검증
# =========================================================
@allure.feature("도구 기능")
@allure.story("퀴즈 생성 도구")
class TestToolButtonState:
    """퀴즈 생성 버튼 활성화 상태 검증 테스트 스위트"""

    @allure.title("[TQ-008] 필수 항목 미선택 시 생성 버튼 비활성화 여부 확인")
    def test_tq008_generate_button_disabled_until_all_required_fields_filled(self, logged_in_driver, base_url):
        """
        [TQ-008] 유형, 난이도, 주제가 모두 입력되어야 [생성] 버튼이 활성화되며,
        하나라도 빠지면 버튼이 비활성화 상태를 유지해야 한다.
        """
        quiz_page = ToolQuizPage(logged_in_driver, base_url)

        quiz_page.open()
        time.sleep(3)

        quiz_page.clear_topic()
        time.sleep(3)

        assert not quiz_page.is_generate_button_enabled(), \
            "[실패] 초기 상태(빈 폼)에서 [생성] 버튼이 활성화되어 있습니다."
        logger.info("Step 2 통과: 초기 상태에서 [생성] 버튼 비활성화 확인")
        time.sleep(3)

        quiz_page.select_type("주관식")
        time.sleep(3)
        assert not quiz_page.is_generate_button_enabled(), \
            "[실패] [유형]만 선택한 상태에서 [생성] 버튼이 활성화되어 있습니다."
        logger.info("Step 3 통과: [유형]만 선택한 상태에서 [생성] 버튼 비활성화 확인")

        quiz_page.select_difficulty("상")
        time.sleep(3)
        assert not quiz_page.is_generate_button_enabled(), \
            "[실패] [유형]+[난이도]만 선택한 상태에서 [생성] 버튼이 활성화되어 있습니다."
        logger.info("Step 4 통과: [유형]+[난이도] 선택 상태에서 [생성] 버튼 비활성화 확인")

        quiz_page.enter_topic("소프트웨어 QA의 기본 개념")
        time.sleep(3)
        assert quiz_page.is_generate_button_enabled(), \
            "[실패] 모든 항목을 입력했으나 [생성] 버튼이 비활성화 상태입니다."
        logger.info("Step 5 통과: 모든 항목 입력 후 [생성] 버튼 활성화 확인")

    @allure.title("[TQ-009] 주제 미입력 시 생성 버튼 비활성화, 입력 시 활성화 확인")
    def test_tq009_generate_button_requires_topic(self, logged_in_driver, base_url):
        """
        [TQ-009] 유형·난이도가 선택된 상태에서도 주제가 비어 있으면 [생성] 버튼이
        비활성화되어야 하며, 주제 입력 후 활성화되어야 한다.
        """
        quiz_page = ToolQuizPage(logged_in_driver, base_url)

        quiz_page.open()
        time.sleep(3)

        quiz_page.clear_topic()
        time.sleep(3)
        assert not quiz_page.is_generate_button_enabled(), \
            "[실패] 주제가 비어 있는 상태에서 [생성] 버튼이 활성화되어 있습니다."
        logger.info("Step 2 통과: 주제 미입력 상태에서 [생성] 버튼 비활성화 확인")

        quiz_page.enter_topic("소프트웨어 QA의 기본 개념")
        time.sleep(3)
        assert quiz_page.is_generate_button_enabled(), \
            "[실패] 주제를 입력했으나 [생성] 버튼이 비활성화 상태입니다."
        logger.info("Step 3 통과: 주제 입력 후 [생성]버튼 활성화 확인")
