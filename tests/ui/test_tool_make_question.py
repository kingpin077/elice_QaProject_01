# -*- coding: utf-8 -*-
"""
퀴즈 생성 도구의 난이도별 문제 생성 결과 검증 테스트-객관식(단일 정답)` (TQ-005).

사전 조건:
- 사용자가 로그인된 상태여야 한다.
- 퀴즈 생성 페이지에 접근 가능한 상태여야 한다.
- 유형은 객관식(단일 선택)으로 고정, 난이도만 변경하며 테스트한다.
"""

import os
import allure
import logging
from pages.tool_question_page import ToolQuestionPage

logger = logging.getLogger(__name__)

FIXED_TOPIC = "세계사 문제를 만들어줘"
QUIZ_TYPE = "객관식 (단일 선택)"
SCREENSHOT_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "screenshots")
# 파일명용 유형 접두사: "객관식 (단일 선택)" → "객관식_단일_선택"
TYPE_PREFIX = QUIZ_TYPE.replace(" (", "_").replace(")", "").replace(" ", "_")

def save_screenshot(screenshot_bytes, filename):
    """스크린샷을 로컬 파일로 저장"""
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    filepath = os.path.join(SCREENSHOT_DIR, filename)
    with open(filepath, "wb") as f:
        f.write(screenshot_bytes)
    logger.info(f"스크린샷 저장: {filepath}")


@allure.feature("도구 기능")
@allure.story("퀴즈 생성 도구")
class TestToolMakeQuestion:
    """난이도별 퀴즈 생성 결과 차이 검증 테스트 스위트"""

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
        """
        [TQ-005] 하/중/상 난이도별로 서로 다른 퀴즈가 생성되어야 한다.

        테스트 절차:
        1. 퀴즈 생성 페이지 접속
        2. 주제 입력칸 초기화
        3. 유형: 객관식 (단일 선택) 선택
        4. 주제: 고정 주제 입력
        5. 난이도 '하' → [다시 생성] → 모달 확인 → 완료 대기 → 스크린샷 저장
        6. 난이도 '중' → [다시 생성] → 모달 확인 → 완료 대기 → 스크린샷 저장
        7. 난이도 '상' → [다시 생성] → 모달 확인 → 완료 대기 → 스크린샷 저장
        ※ 난이도별 결과 차이는 스크린샷을 통해 수동으로 확인
        """
        quiz_page = ToolQuestionPage(logged_in_driver, base_url)

        # 1. 퀴즈 생성 페이지 접속
        with allure.step("퀴즈 생성 페이지 접속"):
            quiz_page.open()
            logger.info("퀴즈 생성 페이지 접속 완료")

        # 2. 이전 세션 주제 입력값 초기화
        with allure.step("주제 입력칸 초기화"):
            quiz_page.clear_topic()
            logger.info("주제 입력칸 초기화 완료")

        # 3. 유형 선택
        with allure.step(f"[유형] '{QUIZ_TYPE}' 선택"):
            quiz_page.select_type(QUIZ_TYPE)
            logger.info(f"유형 선택 완료: {QUIZ_TYPE}")

        # 4. 고정 주제 입력
        with allure.step(f"[주제] '{FIXED_TOPIC}' 입력"):
            quiz_page.enter_topic(FIXED_TOPIC)
            logger.info(f"주제 입력 완료: {FIXED_TOPIC}")

        # ── 5. 난이도 '하' ────────────────────────────────────────────
        with allure.step("난이도 '하' 선택 후 [다시 생성] 클릭 → 확인 모달 '다시 생성' 클릭"):
            quiz_page.select_difficulty("하")
            quiz_page.click_regenerate()
            logger.info("난이도 '하' 선택 및 다시 생성 클릭 (모달 확인 포함)")

        with allure.step("'하' 난이도 퀴즈 생성 완료 대기 및 스크린샷 저장"):
            easy_result = quiz_page.wait_for_new_response()
            screenshot_easy = quiz_page.capture_screenshot()
            allure.attach(screenshot_easy, name="[하] 난이도 퀴즈 결과", attachment_type=allure.attachment_type.PNG)
            save_screenshot(screenshot_easy, f"{TYPE_PREFIX}_하.png")

        assert easy_result, "[실패] '하' 난이도 퀴즈가 생성되지 않았습니다."
        logger.info("Step 5 통과: '하' 난이도 퀴즈 생성 및 스크린샷 저장 완료")

        # ── 6. 난이도 '중' ────────────────────────────────────────────
        with allure.step("난이도 '중' 선택 후 [다시 생성] 클릭 → 확인 모달 '다시 생성' 클릭"):
            quiz_page.select_difficulty("중")
            quiz_page.click_regenerate()
            logger.info("난이도 '중' 선택 및 다시 생성 클릭 (모달 확인 포함)")

        with allure.step("'중' 난이도 퀴즈 생성 완료 대기 및 스크린샷 저장"):
            normal_result = quiz_page.wait_for_new_response()
            screenshot_normal = quiz_page.capture_screenshot()
            allure.attach(screenshot_normal, name="[중] 난이도 퀴즈 결과", attachment_type=allure.attachment_type.PNG)
            save_screenshot(screenshot_normal, f"{TYPE_PREFIX}_중.png")

        assert normal_result, "[실패] '중' 난이도 퀴즈가 생성되지 않았습니다."
        logger.info("Step 6 통과: '중' 난이도 퀴즈 생성 및 스크린샷 저장 완료")

        # ── 7. 난이도 '상' ────────────────────────────────────────────
        with allure.step("난이도 '상' 선택 후 [다시 생성] 클릭 → 확인 모달 '다시 생성' 클릭"):
            quiz_page.select_difficulty("상")
            quiz_page.click_regenerate()
            logger.info("난이도 '상' 선택 및 다시 생성 클릭 (모달 확인 포함)")

        with allure.step("'상' 난이도 퀴즈 생성 완료 대기 및 스크린샷 저장"):
            hard_result = quiz_page.wait_for_new_response()
            screenshot_hard = quiz_page.capture_screenshot()
            allure.attach(screenshot_hard, name="[상] 난이도 퀴즈 결과", attachment_type=allure.attachment_type.PNG)
            save_screenshot(screenshot_hard, f"{TYPE_PREFIX}_상.png")

        assert hard_result, "[실패] '상' 난이도 퀴즈가 생성되지 않았습니다."
        logger.info("Step 7 통과: '상' 난이도 퀴즈 생성 및 스크린샷 저장 완료")
