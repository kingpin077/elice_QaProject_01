"""
수업지도안 도구 기능 테스트 스크립트.
"""
import os
import time
import logging
from pages.ts_page import TSPage
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By


logger = logging.getLogger(__name__)

# 계정이 이미 생성 이력이 있는지 여부
# True: 다시 생성 버튼만 사용 가능
# False: 처음 생성 버튼 사용 가능
IS_ALREADY_GENERATED = True  # ← 상황에 맞게 변경



# --- 테스트 공통 데이터 ---
DEFAULT_SCHOOL_LEVEL = "중학교"
DEFAULT_GRADE        = "1학년"
DEFAULT_SUBJECT      = "국어"
DEFAULT_TOPIC        = "조선시대 시조 문학"
DEFAULT_LESSON_NUM   = "2"
DEFAULT_COMMENT      = "학생 참여형 수업으로 구성해주세요."

# 현재 test_ts.py 파일 위치 기준으로 절대경로 설정
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEST_FILE_PDF     = os.path.join(BASE_DIR, "test_upload_file", "test_file.pdf")
TEST_FILE_JPG     = os.path.join(BASE_DIR, "test_upload_file", "test_file.jpg")
TEST_FILE_INVALID = os.path.join(BASE_DIR, "test_upload_file", "test_file.txt")
TEST_FILE_LARGE   = os.path.join(BASE_DIR, "test_upload_file", "test_file_large.pdf")

class TestLessonPlan:
    """수업지도안 도구 기능 검증 테스트"""

    # ---------------------------------------------------------------------------------
    def test_TS_001_normal_generation(self, logged_in_driver, base_url):
        """
        [TS-001] 도구(수업지도안) 정상 입력 테스트
        임의의 학교, 학년, 과목, 내용, 차시, 기타 요청사항 입력 후
        빠른 생성, 정교한 생성 모두 정상적으로 생성되어야 한다.
        ⚠️ 생성 내용의 정확성은 수동 검증 필요
        """
        ts_page = TSPage(logged_in_driver, base_url)
        ts_page.open()

        # 계정 상태 자동 감지
        if ts_page.is_already_generated():
            logger.info("[TS-001] 이미 생성된 계정 - 다시 생성 모드")
        else:
            logger.info("[TS-001] 첫 생성 계정 - 초기 생성 모드")
            ts_page.fill_required_fields(
                school_level=DEFAULT_SCHOOL_LEVEL,
                grade=DEFAULT_GRADE,
                subject=DEFAULT_SUBJECT,
                topic=DEFAULT_TOPIC,
                lesson_number=DEFAULT_LESSON_NUM
            )
            ts_page.enter_comment(DEFAULT_COMMENT)

        # 빠른 생성
        ts_page.fill_required_fields(
            school_level=DEFAULT_SCHOOL_LEVEL,
            grade=DEFAULT_GRADE,
            subject=DEFAULT_SUBJECT,
            topic=DEFAULT_TOPIC,
            lesson_number=DEFAULT_LESSON_NUM
        )
        ts_page.enter_comment(DEFAULT_COMMENT)
        ts_page.select_quick_generation()
        ts_page.click_generate()

        assert ts_page.wait_for_generation_complete(timeout=120), \
            "빠른 생성이 완료되지 않았습니다."
        content = ts_page.get_result_content()
        assert len(content.strip()) > 0, "빠른 생성 결과가 비어있습니다."
        logger.info(f"[TS-001] 빠른 생성 완료, 내용 길이: {len(content)}")

        # 정교한 생성
        ts_page.select_accurate_generation()
        ts_page.click_generate()

        assert ts_page.wait_for_generation_complete(timeout=300), \
            "정교한 생성이 완료되지 않았습니다."
        content = ts_page.get_result_content()
        assert len(content.strip()) > 0, "정교한 생성 결과가 비어있습니다."
        logger.info(f"[TS-001] 정교한 생성 완료, 내용 길이: {len(content)}")

    # ---------------------------------------------------------------------------------
    def test_TS_002_grade_linked_to_school_level(self, logged_in_driver, base_url):
        ts_page = TSPage(logged_in_driver, base_url)
        ts_page.open()

        # 초기 상태: 학년 비활성화 확인 (미생성 계정만)
        if not ts_page.is_already_generated():
            assert ts_page.is_grade_dropdown_disabled(), \
                "학교급 미선택 상태에서 학년 드롭다운이 활성화되어 있습니다."
            logger.info("[TS-002] 초기 상태: 학년 드롭다운 비활성화 확인")
        else:
            logger.info("[TS-002] 이미 생성된 계정 - 초기 비활성화 확인 생략")

        # 학교급별 학년 목록 확인 (모든 계정 공통)
        ts_page.select_school_level("초등학교")
        grades = ts_page.get_grade_options()
        assert grades == ["1학년", "2학년", "3학년", "4학년", "5학년", "6학년"], \
            f"초등학교 학년 목록이 올바르지 않습니다. 실제: {grades}"
        logger.info(f"[TS-002] 초등학교 학년: {grades}")

        ts_page.select_school_level("중학교")
        grades = ts_page.get_grade_options()
        assert grades == ["1학년", "2학년", "3학년"], \
            f"중학교 학년 목록이 올바르지 않습니다. 실제: {grades}"
        logger.info(f"[TS-002] 중학교 학년: {grades}")

        ts_page.select_school_level("고등학교")
        grades = ts_page.get_grade_options()
        assert grades == ["1학년", "2학년", "3학년"], \
            f"고등학교 학년 목록이 올바르지 않습니다. 실제: {grades}"
        logger.info(f"[TS-002] 고등학교 학년: {grades}")

    # ---------------------------------------------------------------------------------
    def test_TS_003_subject_linked_to_school_level(self, logged_in_driver, base_url):
        ts_page = TSPage(logged_in_driver, base_url)
        ts_page.open()

        # 초기 상태: 과목 비활성화 확인 (미생성 계정만)
        if not ts_page.is_already_generated():
            assert ts_page.is_subject_dropdown_disabled(), \
                "학교급 미선택 상태에서 과목 드롭다운이 활성화되어 있습니다."
            logger.info("[TS-003] 초기 상태: 과목 드롭다운 비활성화 확인")
        else:
            logger.info("[TS-003] 이미 생성된 계정 - 초기 비활성화 확인 생략")

        # 학교급별 과목 목록 확인 (모든 계정 공통)
        ts_page.select_school_level("초등학교")
        subjects = ts_page.get_subject_options()
        expected = ["국어", "영어", "수학", "사회", "과학", "도덕", "음악", "미술", "체육", "실과"]
        assert subjects == expected, \
            f"초등학교 과목 목록이 올바르지 않습니다. 실제: {subjects}"
        logger.info(f"[TS-003] 초등학교 과목: {subjects}")

        ts_page.select_school_level("중학교")
        subjects = ts_page.get_subject_options()
        expected = ["국어", "영어", "수학", "사회", "과학", "정보", "도덕", "기술·가정", "음악", "미술", "체육"]
        assert subjects == expected, \
            f"중학교 과목 목록이 올바르지 않습니다. 실제: {subjects}"
        logger.info(f"[TS-003] 중학교 과목: {subjects}")

        ts_page.select_school_level("고등학교")
        subjects = ts_page.get_subject_options()
        expected = ["국어", "영어", "수학", "사회", "과학", "한국사", "정보", "제2외국어/한문", "기술·가정", "예술", "체육"]
        assert subjects == expected, \
            f"고등학교 과목 목록이 올바르지 않습니다. 실제: {subjects}"
        logger.info(f"[TS-003] 고등학교 과목: {subjects}")

    # ---------------------------------------------------------------------------------
    def test_TS_004_lesson_number_keyboard_input(self, logged_in_driver, base_url):
        """
        [TS-004] 수업 차시 키보드 입력 테스트
        수업 차시 필드에서 키보드 숫자(1~8) 입력 후 엔터 시
        입력한 숫자에 맞는 차시가 선택되어야 한다.
        """
        ts_page = TSPage(logged_in_driver, base_url)
        ts_page.open()

        for number in range(1, 9):
            ts_page.select_lesson_number_by_keyboard(number)
            actual = logged_in_driver.find_element(
                *ts_page.LESSON_NUMBER_INPUT
            ).get_attribute("value")
            assert actual == str(number), \
                f"키보드 {number} 입력 후 차시가 '{actual}'로 선택되었습니다."
            logger.info(f"[TS-004] {number}차시 키보드 선택 확인")

    # ---------------------------------------------------------------------------------
    def test_TS_005_file_upload_normal(self, logged_in_driver, base_url):
        """
        [TS-005] 정상적인 참고자료 파일 업로드 테스트
        100MB 미만 pdf, ppt, jpg 파일 업로드 시 정상적으로 업로드 되어야 한다.
        ⚠️ TEST_FILE_PDF, TEST_FILE_JPG 경로 수정 필요
        """
        
        ts_page = TSPage(logged_in_driver, base_url)
        ts_page.open()

        # 클릭하여 업로드 (PDF)
        ts_page.upload_file_by_click(os.path.abspath(TEST_FILE_PDF))
        time.sleep(1)
        # ⚠️ 업로드 성공 확인 로케이터 추가 필요
        logger.info("[TS-005] PDF 클릭 업로드 완료 - 성공 확인 로케이터 추가 필요")

        # 드래그 앤 드롭 (JPG)
        ts_page.upload_file_by_drag_drop(os.path.abspath(TEST_FILE_JPG))
        time.sleep(1)
        logger.info("[TS-005] JPG 드래그 앤 드롭 업로드 완료 - 성공 확인 로케이터 추가 필요")

    # ---------------------------------------------------------------------------------
    def test_TS_006_multiple_file_upload(self, logged_in_driver, base_url):
        """
        [TS-006] 참고자료 다중/복합 업로드 테스트
        여러 파일을 드래그 앤 드롭으로 동시에 업로드 시 실패해야 한다.
        (파일 탐색기는 1개만 선택 가능, 드래그 앤 드롭으로만 다중 가능)
        """
        ts_page = TSPage(logged_in_driver, base_url)
        ts_page.open()

        # 드래그 앤 드롭으로 여러 파일 동시 업로드 시도
        ts_page.upload_multiple_files_by_drag_drop([
            os.path.abspath(TEST_FILE_PDF),
            os.path.abspath(TEST_FILE_JPG)
        ])
        time.sleep(3)

        assert ts_page.is_upload_failed(), "다중 파일 업로드 시 실패해야 합니다."
        logger.info("[TS-006] 다중 파일 드래그앤드롭 업로드 실패 확인")

    # ---------------------------------------------------------------------------------
    def test_TS_007_unsupported_file_type(self, logged_in_driver, base_url):
        """
        [TS-007] 참고자료 지원하지 않는 파일 테스트
        pdf, ppt, jpg 외 파일 업로드 시 업로드가 실패해야 한다.
        ⚠️ TEST_FILE_INVALID 경로 수정 필요
        """
        ts_page = TSPage(logged_in_driver, base_url)
        ts_page.open()

        # 클릭하여 업로드 (미지원 파일)
        ts_page.upload_file_by_click(os.path.abspath(TEST_FILE_INVALID))
        time.sleep(2)

        ts_page.upload_file_by_click(os.path.abspath(TEST_FILE_INVALID))
        assert ts_page.is_upload_failed(), "[TS-007] 미지원 파일 업로드 시 실패해야 합니다."
        logger.info("[TS-007] 미지원 파일 업로드 실패 확인")

    # ---------------------------------------------------------------------------------
    def test_TS_008_file_size_over_limit(self, logged_in_driver, base_url):
        """
        [TS-008] 참고자료 최대 파일 크기 넘는 테스트
        100MB 이상 파일 업로드 시 업로드가 실패해야 한다.
        ⚠️ TEST_FILE_LARGE 경로 수정 필요
        """

        ts_page = TSPage(logged_in_driver, base_url)
        ts_page.open()

        ts_page.upload_file_by_click(os.path.abspath(TEST_FILE_LARGE))
        time.sleep(2)

        ts_page.upload_file_by_click(os.path.abspath(TEST_FILE_LARGE))
        assert ts_page.is_upload_failed(), "[TS-008] 100MB 초과 파일 업로드 시 실패해야 합니다."
        logger.info("[TS-008] 100MB 초과 파일 업로드 실패 확인")

    # ---------------------------------------------------------------------------------
    def test_TS_009_required_fields_only(self, logged_in_driver, base_url):
        """
        [TS-009] 필수 사항 필드 테스트
        필수 항목(*) 만 입력하고 참고자료, 기타 요청사항 미입력 시
        생성 버튼이 활성화되고 수업지도안이 정상 생성되어야 한다.
        """
        ts_page = TSPage(logged_in_driver, base_url)
        ts_page.open()

        ts_page.fill_required_fields(
            school_level=DEFAULT_SCHOOL_LEVEL,
            grade=DEFAULT_GRADE,
            subject=DEFAULT_SUBJECT,
            topic=DEFAULT_TOPIC,
            lesson_number=DEFAULT_LESSON_NUM
        )
        # 참고자료, 기타 요청사항 미입력 상태

        assert ts_page.is_generate_button_enabled(), \
            "필수 항목 입력 후 생성 버튼이 비활성화 상태입니다."
        logger.info("[TS-009] 생성 버튼 활성화 확인")

        ts_page.click_generate()
        assert ts_page.wait_for_generation_complete(), \
            "필수 항목만 입력 후 수업지도안 생성에 실패했습니다."
        logger.info("[TS-009] 수업지도안 정상 생성 확인")

    # ---------------------------------------------------------------------------------
    def test_TS_010_comment_char_limit(self, logged_in_driver, base_url):
        """
        [TS-010] 기타 요청사항 길이 제한 초과 테스트
        200자 초과 입력 시도 시 200자까지만 입력되어야 한다.
        """
        ts_page = TSPage(logged_in_driver, base_url)
        ts_page.open()

        long_text = "가" * 250  # 200자 초과 입력 시도
        ts_page.enter_comment(long_text)

        actual_value = ts_page.get_comment_value()
        assert len(actual_value) <= 200, \
            f"200자 초과 입력이 허용되었습니다. 실제 입력된 글자 수: {len(actual_value)}"
        logger.info(f"[TS-010] 실제 입력된 글자 수: {len(actual_value)} (최대 200자)")

    # ---------------------------------------------------------------------------------
    def test_TS_011_remove_topic_after_generation(self, logged_in_driver, base_url):
        """
        [TS-011] 생성된 후 교육 내용 제거 후 다시 생성 테스트
        수업지도안 생성 후 교육 내용을 제거하면
        다시 생성 버튼이 비활성화되거나 토스트 메시지가 출력되어야 한다.
        """
        ts_page = TSPage(logged_in_driver, base_url)
        ts_page.open()

        ts_page.fill_required_fields(
            school_level=DEFAULT_SCHOOL_LEVEL,
            grade=DEFAULT_GRADE,
            subject=DEFAULT_SUBJECT,
            topic=DEFAULT_TOPIC,
            lesson_number=DEFAULT_LESSON_NUM
        )
        ts_page.click_generate()
        assert ts_page.wait_for_generation_complete(), "초기 생성 실패"
        logger.info("[TS-011] 초기 생성 완료")

        # 교육 내용 제거
        ts_page.clear_topic()
        logger.info("[TS-011] 교육 내용 제거 완료")

        is_enabled = ts_page.is_generate_button_enabled()
        if is_enabled:
            ts_page.click_generate()
            msg = ts_page.get_field_validation_message(ts_page.TOPIC_INPUT)
            assert len(msg) > 0, \
                "교육 내용 제거 후 다시 생성 시 토스트 메시지가 출력되지 않았습니다."
            logger.info(f"[TS-011] 토스트 메시지: {msg}")
        else:
            logger.info("[TS-011] 교육 내용 제거 후 생성 버튼 비활성화 확인 (정상)")

    # ---------------------------------------------------------------------------------
    def test_TS_012_fields_disabled_during_generation(self, logged_in_driver, base_url):
        """
        [TS-012] 생성 중 입력 필드 비활성화 테스트
        수업지도안 생성 중에는 입력 필드가 비활성화 상태여야 한다.
        """
        ts_page = TSPage(logged_in_driver, base_url)
        ts_page.open()

        ts_page.fill_required_fields(
            school_level=DEFAULT_SCHOOL_LEVEL,
            grade=DEFAULT_GRADE,
            subject=DEFAULT_SUBJECT,
            topic=DEFAULT_TOPIC,
            lesson_number=DEFAULT_LESSON_NUM
        )
        ts_page.click_generate()
        time.sleep(1)  # 생성 시작 대기

        assert ts_page.is_generating(), \
            "생성 중 생성 버튼이 활성화 상태입니다."
        assert ts_page.is_grade_dropdown_disabled(), \
            "생성 중 학년 드롭다운이 활성화 상태입니다."
        assert ts_page.is_subject_dropdown_disabled(), \
            "생성 중 과목 드롭다운이 활성화 상태입니다."
        logger.info("[TS-012] 생성 중 필드 비활성화 확인")

    # ---------------------------------------------------------------------------------
    def test_TS_013_download_result(self, logged_in_driver, base_url):
        ts_page = TSPage(logged_in_driver, base_url)
        ts_page.open()

        # 이미 생성된 계정이 아니면 먼저 생성
        if not ts_page.is_already_generated():
            ts_page.fill_required_fields(
                school_level=DEFAULT_SCHOOL_LEVEL,
                grade=DEFAULT_GRADE,
                subject=DEFAULT_SUBJECT,
                topic=DEFAULT_TOPIC,
                lesson_number=DEFAULT_LESSON_NUM
            )
            ts_page.click_generate()
            assert ts_page.wait_for_generation_complete(), "수업지도안 생성 실패"

        # 생성 완료 후 다운받기
        ts_page.click_download()
        time.sleep(0.5)
        ts_page.click_markdown_download()
        logger.info("[TS-013] 마크다운 다운로드 클릭 확인")

        WebDriverWait(logged_in_driver, 5).until_not(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".MuiModal-backdrop")))

        ts_page.click_download()
        time.sleep(0.5)
        ts_page.click_hwp_download()
        logger.info("[TS-013] HWP 다운로드 클릭 확인")

    # ---------------------------------------------------------------------------------
    def test_TS_014_same_input_regeneration(self, logged_in_driver, base_url):
        """
        [TS-014] 동일 입력 재생성 테스트
        동일한 입력값으로 다시 생성 시 핵심 내용은 유지되면서
        내용이 변경되거나 동일해야 한다.
        ⚠️ 내용 비교는 주관적이므로 생성 완료 여부만 자동 검증
        """
        ts_page = TSPage(logged_in_driver, base_url)
        ts_page.open()

        # 계정 상태 자동 감지
        if ts_page.is_already_generated():
            logger.info("[TS-014] 이미 생성된 계정 - 다시 생성 모드")
        else:
            logger.info("[TS-014] 첫 생성 계정 - 초기 생성 모드")
            ts_page.fill_required_fields(
                school_level=DEFAULT_SCHOOL_LEVEL,
                grade=DEFAULT_GRADE,
                subject=DEFAULT_SUBJECT,
                topic=DEFAULT_TOPIC,
                lesson_number=DEFAULT_LESSON_NUM
            )
            ts_page.enter_comment(DEFAULT_COMMENT)

        ts_page.fill_required_fields(
            school_level=DEFAULT_SCHOOL_LEVEL,
            grade=DEFAULT_GRADE,
            subject=DEFAULT_SUBJECT,
            topic=DEFAULT_TOPIC,
            lesson_number=DEFAULT_LESSON_NUM
        )

        # 1차 생성
        ts_page.click_generate()
        assert ts_page.wait_for_generation_complete(), "1차 생성 실패"
        first_content = ts_page.get_result_content()
        logger.info(f"[TS-014] 1차 생성 완료, 내용 길이: {len(first_content)}")

        # 동일 입력으로 재생성
        ts_page.click_generate()
        assert ts_page.wait_for_generation_complete(), "2차 생성 실패"
        second_content = ts_page.get_result_content()
        logger.info(f"[TS-014] 2차 생성 완료, 내용 길이: {len(second_content)}")

        assert len(second_content.strip()) > 0, "재생성 결과가 비어있습니다."
        logger.info("[TS-014] 동일 입력 재생성 완료 ✅ (내용 동일/유사 여부는 수동 확인 필요)")

    # ---------------------------------------------------------------------------------
    def test_TS_015_quick_vs_accurate_generation(self, logged_in_driver, base_url):
        """
        [TS-015] 빠른 생성, 정교한 생성 비교 테스트
        정교한 생성이 빠른 생성보다 소요 시간이 길어야 한다.
        ⚠️ 결과물 퀄리티 비교는 수동 확인 필요
        """
        ts_page = TSPage(logged_in_driver, base_url)
        ts_page.open()

        # 계정 상태 자동 감지
        if ts_page.is_already_generated():
            logger.info("[TS-015] 이미 생성된 계정 - 다시 생성 모드")
        else:
            logger.info("[TS-015] 첫 생성 계정 - 초기 생성 모드")
            ts_page.fill_required_fields(
                school_level=DEFAULT_SCHOOL_LEVEL,
                grade=DEFAULT_GRADE,
                subject=DEFAULT_SUBJECT,
                topic=DEFAULT_TOPIC,
                lesson_number=DEFAULT_LESSON_NUM
            )
            ts_page.enter_comment(DEFAULT_COMMENT)

        # 빠른 생성 시간 측정
        ts_page.fill_required_fields(
            school_level=DEFAULT_SCHOOL_LEVEL,
            grade=DEFAULT_GRADE,
            subject=DEFAULT_SUBJECT,
            topic=DEFAULT_TOPIC,
            lesson_number=DEFAULT_LESSON_NUM
        )
        ts_page.select_quick_generation()
        quick_start = time.time()
        ts_page.click_generate()
        assert ts_page.wait_for_generation_complete(timeout=120), "빠른 생성 실패"
        quick_time = time.time() - quick_start
        logger.info(f"[TS-015] 빠른 생성 소요 시간: {quick_time:.1f}초")

        # 정교한 생성 시간 측정
        ts_page.select_accurate_generation()
        accurate_start = time.time()
        ts_page.click_generate()
        assert ts_page.wait_for_generation_complete(timeout=300), "정교한 생성 실패"
        accurate_time = time.time() - accurate_start
        logger.info(f"[TS-015] 정교한 생성 소요 시간: {accurate_time:.1f}초")

        assert accurate_time > quick_time, \
            f"[BUG] 정교한 생성({accurate_time:.1f}초)이 빠른 생성({quick_time:.1f}초)보다 빠릅니다."
        logger.info(f"[TS-015] 정교한 생성이 {accurate_time - quick_time:.1f}초 더 소요됨 ✅")
