"""
수업지도안 도구 기능 테스트 스크립트.
"""
import os
import time
import logging
import pytest
import glob
import allure
from pages.ts_page import TSPage
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC


logger = logging.getLogger(__name__)

# --- 테스트 공통 데이터 ---
DEFAULT_SCHOOL_LEVEL = "중학교"
DEFAULT_GRADE        = "1학년"
DEFAULT_SUBJECT      = "국어"
DEFAULT_TOPIC        = "조선시대 시조 문학"
DEFAULT_LESSON_NUM   = "2"
DEFAULT_COMMENT      = "학생 참여형 수업으로 구성해주세요."

# 업로드 파일 경로 (test_ts.py 기준 상위 2단계 → test_upload_file 폴더 내 파일)
BASE_DIR          = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TEST_FILE_PDF     = os.path.join(BASE_DIR, "test_upload_file", "test_file.pdf")
TEST_FILE_JPG     = os.path.join(BASE_DIR, "test_upload_file", "test_file.jpg")
TEST_FILE_INVALID = os.path.join(BASE_DIR, "test_upload_file", "test_file.txt")
TEST_FILE_LARGE   = os.path.join(BASE_DIR, "test_upload_file", "test_file_large.pdf")


# --- Fixture ---
@pytest.fixture
def ts_page(logged_in_driver, base_url):
    """수업지도안 페이지 픽스처 - 페이지 이동 포함"""
    page = TSPage(logged_in_driver, base_url)
    page.open()
    return page

@allure.feature("도구 기능")
@allure.story("수업지도안 도구")
class TestLessonPlan:
    """수업지도안 도구 기능 검증 테스트"""

    # ---------------------------------------------------------------------------------
    @pytest.mark.smoke
    @pytest.mark.slow
    @allure.title("[TS-001] 도구(수업지도안) 정상 입력 테스트")
    @allure.description("""
        임의의 학교, 학년, 과목, 내용, 차시, 기타 요청사항 입력 후
        빠른 생성, 정교한 생성 모두 정상적으로 생성되어야 한다.
        *** 생성 내용의 정확성은 수동 검증 필요
    """)
    def test_TS_001_normal_generation(self, logged_in_driver, base_url, ts_page):
        if ts_page.is_already_generated():
            logger.info("[TS-001] 이미 생성된 계정 - 다시 생성 모드") #이미 생성된 계정일시 이미 이전 입력된 값이 적용되어 있음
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
        ts_page.select_quick_generation()
        ts_page.click_generate()

        assert ts_page.wait_for_generation_complete(timeout=120), \
            "[BUG] 빠른 생성이 완료되지 않았습니다."
        content = ts_page.get_result_content()
        assert len(content.strip()) > 0, "[BUG] 빠른 생성 결과가 비어있습니다."
        logger.info(f"[TS-001] 빠른 생성 완료, 내용 길이: {len(content)}")

        # 정교한 생성
        ts_page.select_accurate_generation()
        ts_page.click_generate()

        assert ts_page.wait_for_generation_complete(timeout=300), \
            "[BUG] 정교한 생성이 완료되지 않았습니다."
        content = ts_page.get_result_content()
        assert len(content.strip()) > 0, "[BUG] 정교한 생성 결과가 비어있습니다."
        logger.info(f"[TS-001] 정교한 생성 완료, 내용 길이: {len(content)}")

    # ---------------------------------------------------------------------------------
    @allure.title("[TS-002] 학교급에 연동된 학년 테스트")
    @allure.description(""" 학교급 선택 전 학년 드롭다운은 비활성화,
        학교급 선택 후 해당 학교급에 맞는 학년이 나열되어야 한다.
    """)
    @pytest.mark.parametrize("school_level, expected_grades", [
        ("초등학교", ["1학년", "2학년", "3학년", "4학년", "5학년", "6학년"]),
        ("중학교",   ["1학년", "2학년", "3학년"]),
        ("고등학교", ["1학년", "2학년", "3학년"]),
    ])
    def test_TS_002_grade_linked_to_school_level(self, logged_in_driver, base_url, ts_page, school_level, expected_grades):

        if not ts_page.is_already_generated():
            assert ts_page.is_grade_dropdown_disabled(), \
                "[BUG] 학교급 미선택 상태에서 학년 드롭다운이 활성화되어 있습니다."
            logger.info("[TS-002] 초기 상태: 학년 드롭다운 비활성화 확인")
        else:
            logger.info("[TS-002] 이미 생성된 계정 - 초기 비활성화 확인 생략")

        ts_page.select_school_level(school_level)
        grades = ts_page.get_grade_options()
        assert grades == expected_grades, \
            f"[BUG] {school_level} 학년 목록이 올바르지 않습니다. 실제: {grades}"
        logger.info(f"[TS-002] {school_level} 학년: {grades}")

    # ---------------------------------------------------------------------------------
    @allure.title("[TS-003] 학교급에 연동된 과목 테스트")
    @allure.description(""" 학교급 선택 전 과목 드롭다운은 비활성화,
        학교급 선택 후 해당 학교급에 맞는 과목이 나열되어야 한다.
    """)
    @pytest.mark.parametrize("school_level, expected_subjects", [
        ("초등학교", ["국어", "영어", "수학", "사회", "과학", "도덕", "음악", "미술", "체육", "실과"]),
        ("중학교",   ["국어", "영어", "수학", "사회", "과학", "정보", "도덕", "기술·가정", "음악", "미술", "체육"]),
        ("고등학교", ["국어", "영어", "수학", "사회", "과학", "한국사", "정보", "제2외국어/한문", "기술·가정", "예술", "체육"]),
    ])
    def test_TS_003_subject_linked_to_school_level(self, logged_in_driver, base_url, ts_page, school_level, expected_subjects):

        if not ts_page.is_already_generated():
            assert ts_page.is_subject_dropdown_disabled(), \
                "[BUG] 학교급 미선택 상태에서 과목 드롭다운이 활성화되어 있습니다."
            logger.info("[TS-003] 초기 상태: 과목 드롭다운 비활성화 확인")
        else:
            logger.info("[TS-003] 이미 생성된 계정 - 초기 비활성화 확인 생략")

        ts_page.select_school_level(school_level)
        subjects = ts_page.get_subject_options()
        assert subjects == expected_subjects, \
            f"[BUG] {school_level} 과목 목록이 올바르지 않습니다. 실제: {subjects}"
        logger.info(f"[TS-003] {school_level} 과목: {subjects}")

    # ---------------------------------------------------------------------------------
    @allure.title("[TS-004] 수업 차시 키보드 입력 테스트")
    @allure.description(""" 수업 차시 필드에서 키보드 숫자(1~8) 입력 후 엔터 시
        입력한 숫자에 맞는 차시가 선택되어야 한다.
    """)
    def test_TS_004_lesson_number_keyboard_input(self, logged_in_driver, base_url, ts_page):

        for number in range(1, 9):
            ts_page.select_lesson_number_by_keyboard(number)
            actual = ts_page.wait.until(
                EC.presence_of_element_located(ts_page.LESSON_NUMBER_INPUT)
            ).get_attribute("value")
            assert actual == str(number), \
                f"[BUG] 키보드 {number} 입력 후 차시가 '{actual}'로 선택되었습니다."
            logger.info(f"[TS-004] {number}차시 키보드 선택 확인")

    # ---------------------------------------------------------------------------------
    @allure.title("[TS-005] 정상적인 참고자료 파일 업로드 테스트")
    @allure.description(""" 100MB 미만 pdf, jpg 파일 업로드 시 정상적으로 업로드 되어야 한다.
        ***수동 테스트 필요***
        """)
    def test_TS_005_file_upload_normal(self, logged_in_driver, base_url, ts_page):

        # PDF - 클릭 업로드
        ts_page.upload_file_by_click(os.path.abspath(TEST_FILE_PDF))
        assert ts_page.is_upload_successful(), "[BUG] [TS-005] PDF 업로드 실패"
        logger.info("[TS-005] PDF 클릭 업로드 확인")

        ts_page.open()

        # JPG - 드래그앤드롭 업로드
        ts_page.upload_file_by_drag_drop(os.path.abspath(TEST_FILE_JPG))
        assert ts_page.is_upload_successful(), "[BUG] [TS-005] JPG 드래그앤드롭 업로드 실패"
        logger.info("[TS-005] JPG 드래그앤드롭 업로드 확인 ***수동 테스트 필요***")

    # ---------------------------------------------------------------------------------
    @allure.title("[TS-006] 참고자료 다중/복합 업로드 테스트")
    @allure.description(""" 여러 파일을 드래그 앤 드롭으로 동시에 업로드 시 실패해야 한다.
        ***수동 테스트 필요***
        """)
    def test_TS_006_multiple_file_upload(self, logged_in_driver, base_url, ts_page):

        ts_page.upload_multiple_files_by_drag_drop([
            os.path.abspath(TEST_FILE_PDF),
            os.path.abspath(TEST_FILE_JPG)
        ])
        assert ts_page.is_upload_failed(), "[BUG] 다중 파일 업로드 시 실패해야 합니다."
        logger.info("[TS-006] 다중 파일 드래그앤드롭 업로드 실패 확인 ***수동 테스트 필요***")

    # ---------------------------------------------------------------------------------
    @allure.title("[TS-007, TS-008] 업로드 실패 테스트")
    @allure.description(""" 미지원 파일 형식 또는 100MB 초과 파일 업로드 시 실패해야 한다. """)
    @pytest.mark.parametrize("filepath, description", [
        (TEST_FILE_INVALID, "미지원 파일(.txt)"),
        (TEST_FILE_LARGE,   "100MB 초과 파일"),
    ])
    def test_TS_007_008_upload_failed(self, logged_in_driver, base_url, ts_page, filepath, description):

        ts_page.upload_file_by_click(os.path.abspath(filepath))
        assert ts_page.is_upload_failed(), \
            f"[BUG] [{description}] 업로드 시 실패해야 합니다."
        logger.info(f"[TS-007_미지원파일/TS-008_100MB초과파일] {description} 업로드 실패 확인")

    # ---------------------------------------------------------------------------------
    @pytest.mark.smoke
    @allure.title("[TS-009] 필수 사항 필드 테스트")
    @allure.description(""" 필수 항목(*) 만 입력하고 참고자료, 기타 요청사항 미입력 시
        생성 버튼이 활성화되고 수업지도안이 정상 생성되어야 한다. """)
    def test_TS_009_required_fields_only(self, logged_in_driver, base_url, ts_page):

        ts_page.fill_required_fields(
            school_level=DEFAULT_SCHOOL_LEVEL,
            grade=DEFAULT_GRADE,
            subject=DEFAULT_SUBJECT,
            topic=DEFAULT_TOPIC,
            lesson_number=DEFAULT_LESSON_NUM
        )
        assert ts_page.is_generate_button_enabled(), \
            "[BUG] 필수 항목 입력 후 생성 버튼이 비활성화 상태입니다."
        logger.info("[TS-009] 생성 버튼 활성화 확인")

        ts_page.click_generate()
        assert ts_page.wait_for_generation_complete(), \
            "[BUG] 필수 항목만 입력 후 수업지도안 생성에 실패했습니다."
        logger.info("[TS-009] 수업지도안 정상 생성 확인")

    # ---------------------------------------------------------------------------------
    @allure.title("[TS-010] 기타 요청사항 길이 제한 초과 테스트")
    @allure.description(""" 200자 초과 입력 시도 시 200자까지만 입력되어야 한다. """)
    def test_TS_010_comment_char_limit(self, logged_in_driver, base_url, ts_page):

        long_text = "가" * 250
        ts_page.enter_comment(long_text)

        actual_value = ts_page.get_comment_value()
        assert len(actual_value) <= 200, \
            f"[BUG] 200자 초과 입력이 허용되었습니다. 실제 입력된 글자 수: {len(actual_value)}"
        logger.info(f"[TS-010] 실제 입력된 글자 수: {len(actual_value)} (최대 200자)")

    # ---------------------------------------------------------------------------------
    @allure.title("[TS-011] 생성된 후 교육 내용 제거 후 다시 생성 테스트")
    @allure.description(""" 수업지도안 생성 후 교육 내용을 제거하면
        다시 생성 버튼이 비활성화되거나 토스트 메시지가 출력되어야 한다. """)
    @pytest.mark.slow
    def test_TS_011_remove_topic_after_generation(self, logged_in_driver, base_url, ts_page):

        ts_page.fill_required_fields(
            school_level=DEFAULT_SCHOOL_LEVEL,
            grade=DEFAULT_GRADE,
            subject=DEFAULT_SUBJECT,
            topic=DEFAULT_TOPIC,
            lesson_number=DEFAULT_LESSON_NUM
        )
        ts_page.select_quick_generation()
        ts_page.click_generate()
        assert ts_page.wait_for_generation_complete(), "[BUG] 초기 생성 실패"
        logger.info("[TS-011] 초기 생성 완료")

        ts_page.clear_topic()
        logger.info("[TS-011] 교육 내용 제거 완료")

        is_enabled = ts_page.is_generate_button_enabled()
        if is_enabled:
            ts_page.click_generate()
            msg = ts_page.get_field_validation_message(ts_page.TOPIC_INPUT)
            assert len(msg) > 0, \
                "[BUG] 교육 내용 제거 후 다시 생성 시 토스트 메시지가 출력되지 않았습니다."
            logger.info(f"[TS-011] 토스트 메시지: {msg}")
        else:
            logger.info("[TS-011] 교육 내용 제거 후 생성 버튼 비활성화 확인 (정상)")

    # ---------------------------------------------------------------------------------
    @allure.title("[TS-012] 생성 중 입력 필드 비활성화 테스트")
    @allure.description(""" 수업지도안 생성 중에는 입력 필드가 비활화 상태여야 한다. """)
    def test_TS_012_fields_disabled_during_generation(self, logged_in_driver, base_url, ts_page):

        ts_page.fill_required_fields(
            school_level=DEFAULT_SCHOOL_LEVEL,
            grade=DEFAULT_GRADE,
            subject=DEFAULT_SUBJECT,
            topic=DEFAULT_TOPIC,
            lesson_number=DEFAULT_LESSON_NUM
        )
        ts_page.click_generate()

        WebDriverWait(logged_in_driver, 15).until(
            lambda d: ts_page.is_generating()
        )

        assert ts_page.is_generating(), \
            "[BUG] 생성 중 생성 버튼이 활성화 상태입니다."
        assert ts_page.is_grade_dropdown_disabled(), \
            "[BUG] 생성 중 학년 드롭다운이 활성화 상태입니다."
        assert ts_page.is_subject_dropdown_disabled(), \
            "[BUG] 생성 중 과목 드롭다운이 활성화 상태입니다."
        logger.info("[TS-012] 생성 중 필드 비활성화 확인")

    # ---------------------------------------------------------------------------------
    @pytest.mark.smoke
    @allure.title("[TS-013] 생성 결과 다운받기 테스트")
    @allure.description(""" 생성된 수업지도안을 마크다운 및 HWP 파일로 다운로드할 수 있어야 한다. """)
    @pytest.mark.slow
    def test_TS_013_download_result(self, logged_in_driver, base_url, ts_page):

        if not ts_page.is_already_generated():
            ts_page.fill_required_fields(
                school_level=DEFAULT_SCHOOL_LEVEL,
                grade=DEFAULT_GRADE,
                subject=DEFAULT_SUBJECT,
                topic=DEFAULT_TOPIC,
                lesson_number=DEFAULT_LESSON_NUM
            )
            ts_page.click_generate()
            assert ts_page.wait_for_generation_complete(), "[BUG] 수업지도안 생성 실패"

        download_dir = os.path.abspath("test_results_file")

        ts_page.click_download()

        # 클릭 전 기존 파일 목록 기록
        before_md = glob.glob(os.path.join(download_dir, "*.md"))
        md_element = ts_page.wait.until(
            EC.visibility_of_element_located(ts_page.MARKDOWN_DOWNLOAD)
        )
        assert ".md" in md_element.get_attribute("href"), \
            "[BUG] 마크다운 다운로드 링크가 올바르지 않습니다."
        ts_page.click_markdown_download()
        md_files = ts_page.wait_for_download(download_dir, "md", before_files=before_md)
        assert len(md_files) > 0, "[BUG] 마크다운 파일이 다운로드되지 않았습니다."
        logger.info(f"[TS-013] 마크다운 다운로드 완료: {md_files[0]}")

        # 클릭 전 기존 파일 목록 기록
        before_hwp = glob.glob(os.path.join(download_dir, "*.hwp"))
        hwp_element = ts_page.wait.until(
        EC.visibility_of_element_located(ts_page.HWP_DOWNLOAD)
    )
        assert ".hwp" in hwp_element.get_attribute("href"), \
            "[BUG] HWP 다운로드 링크가 올바르지 않습니다."
        ts_page.click_hwp_download()
        hwp_files = ts_page.wait_for_download(download_dir, "hwp", before_files=before_hwp)
        assert len(hwp_files) > 0, "[BUG] HWP 파일이 다운로드되지 않았습니다."
        logger.info(f"[TS-013] HWP 다운로드 완료: {hwp_files[0]}")

            # ---------------------------------------------------------------------------------
    @allure.title("[TS-014] 동일 입력 재생성 테스트")
    @allure.description(""" 동일한 입력값으로 다시 생성 시 생성 완료 여부 자동 검증
        *** 내용 비교는 주관적이므로 수동 확인 필요 """)
    @pytest.mark.slow
    def test_TS_014_same_input_regeneration(self, logged_in_driver, base_url, ts_page):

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

        ts_page.select_quick_generation() #빠른 생성 모드 (빠르게 테스트 하기 위해)
        ts_page.click_generate()
        assert ts_page.wait_for_generation_complete(), "[BUG] 1차 생성 실패"
        first_content = ts_page.get_result_content()
        logger.info(f"[TS-014] 1차 생성 완료, 내용 길이: {len(first_content)}")

        ts_page.click_generate()
        assert ts_page.wait_for_generation_complete(), "[BUG] 2차 생성 실패"
        second_content = ts_page.get_result_content()
        logger.info(f"[TS-014] 2차 생성 완료, 내용 길이: {len(second_content)}")

        assert len(second_content.strip()) > 0, "[BUG] 재생성 결과가 비어있습니다."
        logger.info("[TS-014] 동일 입력 재생성 완료 ✅ (내용 동일/유사 여부는 수동 확인 필요)")

    # ---------------------------------------------------------------------------------
    @allure.title("[TS-015] 빠른 생성, 정교한 생성 비교 테스트")
    @allure.description(""" 정교한 생성이 빠른 생성보다 소요 시간이 길어야 한다.
        *** 결과물 퀄리티 비교는 수동 확인 필요 """)
    @pytest.mark.slow
    def test_TS_015_quick_vs_accurate_generation(self, logged_in_driver, base_url, ts_page):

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

        ts_page.select_quick_generation()
        quick_start = time.time()
        ts_page.click_generate()
        assert ts_page.wait_for_generation_complete(timeout=120), "[BUG] 빠른 생성 실패"
        quick_time = time.time() - quick_start
        logger.info(f"[TS-015] 빠른 생성 소요 시간: {quick_time:.1f}초")

        ts_page.select_accurate_generation()
        accurate_start = time.time()
        ts_page.click_generate()
        assert ts_page.wait_for_generation_complete(timeout=300), "[BUG] 정교한 생성 실패"
        accurate_time = time.time() - accurate_start
        logger.info(f"[TS-015] 정교한 생성 소요 시간: {accurate_time:.1f}초")

        assert accurate_time > quick_time, \
            f"[BUG] 정교한 생성({accurate_time:.1f}초)이 빠른 생성({quick_time:.1f}초)보다 빠릅니다."
        logger.info(f"[TS-015] 정교한 생성이 {accurate_time - quick_time:.1f}초 더 소요됨 ✅")
