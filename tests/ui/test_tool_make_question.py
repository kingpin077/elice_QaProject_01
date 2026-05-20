# -*- coding: utf-8 -*-
"""
퀴즈 생성 도구의 난이도별 문제 생성 결과 검증 테스트 (TQ-005 ~ TQ-007).

사전 조건:
- 사용자가 로그인된 상태여야 한다.
- 퀴즈 생성 페이지에 접근 가능한 상태여야 한다.
- 유형은 각 클래스별로 고정, 난이도만 변경하며 테스트한다.
"""

import os
import allure
import logging
from pages.tool_question_page import ToolQuestionPage

logger = logging.getLogger(__name__)

FIXED_TOPIC = "조선시대 정치 제도"
SCREENSHOT_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "screenshots")


def save_screenshot(screenshot_bytes, filename):
    """스크린샷을 로컬 파일로 저장"""
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    filepath = os.path.join(SCREENSHOT_DIR, filename)
    with open(filepath, "wb") as f:
        f.write(screenshot_bytes)
    logger.info(f"스크린샷 저장: {filepath}")


# =========================================================
# TQ-005: 객관식 (단일 선택)
# =========================================================
@allure.feature("도구 기능")
@allure.story("퀴즈 생성 도구")
class TestToolMakeQuestionSingle:
    """난이도별 퀴즈 생성 결과 차이 검증 - 객관식(단일 선택)"""

    QUIZ_TYPE   = "객관식 (단일 선택)"
    TYPE_PREFIX = "객관식_단일_선택"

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
        quiz_page = ToolQuestionPage(logged_in_driver, base_url)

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
            save_screenshot(screenshot, f"{self.TYPE_PREFIX}_하.png")

        assert easy_result, "[실패] '하' 난이도 퀴즈가 생성되지 않았습니다."

        with allure.step("난이도 '중' 선택 후 [다시 생성]"):
            quiz_page.select_difficulty("중")
            quiz_page.click_regenerate()

        with allure.step("'중' 난이도 퀴즈 생성 완료 대기 및 스크린샷 저장"):
            normal_result = quiz_page.wait_for_new_response()
            screenshot = quiz_page.capture_screenshot()
            allure.attach(screenshot, name="[중] 난이도 퀴즈 결과", attachment_type=allure.attachment_type.PNG)
            save_screenshot(screenshot, f"{self.TYPE_PREFIX}_중.png")

        assert normal_result, "[실패] '중' 난이도 퀴즈가 생성되지 않았습니다."

        with allure.step("난이도 '상' 선택 후 [다시 생성]"):
            quiz_page.select_difficulty("상")
            quiz_page.click_regenerate()

        with allure.step("'상' 난이도 퀴즈 생성 완료 대기 및 스크린샷 저장"):
            hard_result = quiz_page.wait_for_new_response()
            screenshot = quiz_page.capture_screenshot()
            allure.attach(screenshot, name="[상] 난이도 퀴즈 결과", attachment_type=allure.attachment_type.PNG)
            save_screenshot(screenshot, f"{self.TYPE_PREFIX}_상.png")

        assert hard_result, "[실패] '상' 난이도 퀴즈가 생성되지 않았습니다."


# =========================================================
# TQ-006: 객관식 (복수 선택)
# =========================================================
@allure.feature("도구 기능")
@allure.story("퀴즈 생성 도구")
class TestToolMakeQuestionMultiple:
    """난이도별 퀴즈 생성 결과 차이 검증 - 객관식(복수 선택)"""

    QUIZ_TYPE   = "객관식 (복수 선택)"
    TYPE_PREFIX = "객관식_복수_선택"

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
        quiz_page = ToolQuestionPage(logged_in_driver, base_url)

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
            save_screenshot(screenshot, f"{self.TYPE_PREFIX}_하.png")

        assert easy_result, "[실패] '하' 난이도 퀴즈가 생성되지 않았습니다."

        with allure.step("난이도 '중' 선택 후 [다시 생성]"):
            quiz_page.select_difficulty("중")
            quiz_page.click_regenerate()

        with allure.step("'중' 난이도 퀴즈 생성 완료 대기 및 스크린샷 저장"):
            normal_result = quiz_page.wait_for_new_response()
            screenshot = quiz_page.capture_screenshot()
            allure.attach(screenshot, name="[중] 난이도 퀴즈 결과", attachment_type=allure.attachment_type.PNG)
            save_screenshot(screenshot, f"{self.TYPE_PREFIX}_중.png")

        assert normal_result, "[실패] '중' 난이도 퀴즈가 생성되지 않았습니다."

        with allure.step("난이도 '상' 선택 후 [다시 생성]"):
            quiz_page.select_difficulty("상")
            quiz_page.click_regenerate()

        with allure.step("'상' 난이도 퀴즈 생성 완료 대기 및 스크린샷 저장"):
            hard_result = quiz_page.wait_for_new_response()
            screenshot = quiz_page.capture_screenshot()
            allure.attach(screenshot, name="[상] 난이도 퀴즈 결과", attachment_type=allure.attachment_type.PNG)
            save_screenshot(screenshot, f"{self.TYPE_PREFIX}_상.png")

        assert hard_result, "[실패] '상' 난이도 퀴즈가 생성되지 않았습니다."


# =========================================================
# TQ-007: 주관식
# =========================================================
@allure.feature("도구 기능")
@allure.story("퀴즈 생성 도구")
class TestToolMakeQuestionSubjective:
    """난이도별 퀴즈 생성 결과 차이 검증 - 주관식"""

    QUIZ_TYPE   = "주관식"
    TYPE_PREFIX = "주관식"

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
        quiz_page = ToolQuestionPage(logged_in_driver, base_url)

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
            save_screenshot(screenshot, f"{self.TYPE_PREFIX}_하.png")

        assert easy_result, "[실패] '하' 난이도 퀴즈가 생성되지 않았습니다."

        with allure.step("난이도 '중' 선택 후 [다시 생성]"):
            quiz_page.select_difficulty("중")
            quiz_page.click_regenerate()

        with allure.step("'중' 난이도 퀴즈 생성 완료 대기 및 스크린샷 저장"):
            normal_result = quiz_page.wait_for_new_response()
            screenshot = quiz_page.capture_screenshot()
            allure.attach(screenshot, name="[중] 난이도 퀴즈 결과", attachment_type=allure.attachment_type.PNG)
            save_screenshot(screenshot, f"{self.TYPE_PREFIX}_중.png")

        assert normal_result, "[실패] '중' 난이도 퀴즈가 생성되지 않았습니다."

        with allure.step("난이도 '상' 선택 후 [다시 생성]"):
            quiz_page.select_difficulty("상")
            quiz_page.click_regenerate()

        with allure.step("'상' 난이도 퀴즈 생성 완료 대기 및 스크린샷 저장"):
            hard_result = quiz_page.wait_for_new_response()
            screenshot = quiz_page.capture_screenshot()
            allure.attach(screenshot, name="[상] 난이도 퀴즈 결과", attachment_type=allure.attachment_type.PNG)
            save_screenshot(screenshot, f"{self.TYPE_PREFIX}_상.png")

        assert hard_result, "[실패] '상' 난이도 퀴즈가 생성되지 않았습니다."
