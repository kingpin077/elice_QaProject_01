"""
수업지도안 도구 페이지의 UI 요소와 액션을 정의한 Page Object Model 클래스.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.action_chains import ActionChains
from .base_page import BasePage
from .tool_page import ToolPage
import glob
import os

class TSPage(BasePage):
    """수업지도안 도구 페이지 조작 및 검증 클래스"""

    TOOL_INDEX = 2  # 도구 목록에서 수업지도안이 위치한 인덱스 (0부터 시작)

    # --- 입력 필드 Locators (hidden inputs - 값 확인용) ---
    SCHOOL_LEVEL_INPUT  = (By.CSS_SELECTOR, "input[name='school_level']")
    SCHOOL_YEAR_INPUT   = (By.CSS_SELECTOR, "input[name='school_year']")
    SUBJECT_INPUT       = (By.CSS_SELECTOR, "input[name='subject']")
    TOPIC_INPUT         = (By.CSS_SELECTOR, "input[name='topic']")
    LESSON_NUMBER_INPUT = (By.CSS_SELECTOR, "input[name='lesson_number']")
    COMMENT_TEXTAREA    = (By.CSS_SELECTOR, "textarea[name='comment']")

    # --- 라디오 버튼 Locators ---
    QUICK_GENERATION    = (By.CSS_SELECTOR, "input[type='radio'][value='basic']")
    ACCURATE_GENERATION = (By.CSS_SELECTOR, "input[type='radio'][value='advanced']")

    # --- 버튼 Locators ---
    GENERATE_BUTTON     = (By.CSS_SELECTOR, "button[form='tool-factory-syllabus_generation']")
    REGENERATE_DIALOG_BUTTON = (By.CSS_SELECTOR, ".MuiDialog-container button[form='tool-factory-syllabus_generation']")

    # --- 파일 업로드 Locators ---
    FILE_DROPZONE       = (By.CSS_SELECTOR, "[data-part='dropzone']")
    FILE_INPUT          = (By.CSS_SELECTOR, "input[type='file'][accept='.pdf,.ppt,.jpg']") 
    UPLOAD_SUCCESS      = (By.CSS_SELECTOR, "[data-part='item']:not([data-status='error'])")  
    UPLOAD_FAILED       = (By.CSS_SELECTOR, "[data-status='error'] [data-testid='circle-exclamationIcon']")

    # --- 생성 결과 Locators ---
    RESULT_PANEL        = (By.CSS_SELECTOR, "[data-panel='output']")
    RESULT_SUCCESS_ICON = (By.CSS_SELECTOR, "[data-testid='circle-checkIcon']")
    RESULT_CONTENT      = (By.CSS_SELECTOR, ".elice-aichat__markdown")
    DOWNLOAD_BUTTON     = (By.CSS_SELECTOR, "button.MuiButton-containedInherit") 
    MARKDOWN_DOWNLOAD   = (By.CSS_SELECTOR, "a[role='menuitem'][href*='.md']")
    HWP_DOWNLOAD        = (By.CSS_SELECTOR, "a[role='menuitem'][href*='.hwp']")

    # --- 드롭다운 옵션 Locators ---
    DROPDOWN_LISTBOX    = (By.CSS_SELECTOR, "ul[role='listbox']")
    DROPDOWN_OPTION     = (By.CSS_SELECTOR, "ul[role='listbox'] li[role='option']")

    def __init__(self, driver, base_url):
        super().__init__(driver)
        self.base_url = base_url

    # --- 페이지 이동 ---
    def open(self):
        """도구 목록 페이지에서 data-index=2로 수업지도안 진입"""
        tool_page = ToolPage(self.driver, self.base_url)
        tool_page.open()
        tool_page.click_tool_by_index(self.TOOL_INDEX)
        self.wait.until(EC.visibility_of_element_located(self.TOPIC_INPUT))

    # --- MUI Select 공통 헬퍼 ---

    def is_already_generated(self):
        """이미 생성된 이력이 있는지 확인"""
        try:
            self.driver.find_element(*self.RESULT_SUCCESS_ICON)
            return True
        except Exception:
            return False
    
    def _open_dropdown(self, input_name):
        """MUI Select 드롭다운 열기"""
        # 클릭 전 backdrop 사라질 때까지 대기
        try:
            WebDriverWait(self.driver, 3).until(
                EC.invisibility_of_element_located(
                    (By.CSS_SELECTOR, ".MuiBackdrop-root")
                )
            )
        except Exception:
            pass

        element = self.driver.execute_script("""
            var input = document.querySelector('input[aria-hidden="true"][name="' + arguments[0] + '"]');
            return input.parentElement.querySelector('[role="combobox"]');
        """, input_name)
        element.click()  # JS 클릭 아닌 Selenium 클릭
        self.wait.until(EC.visibility_of_element_located(self.DROPDOWN_LISTBOX))
        
    def _select_option(self, text):
        """열린 드롭다운에서 텍스트로 옵션 선택"""
        options = self.wait.until(EC.presence_of_all_elements_located(self.DROPDOWN_OPTION))
        for option in options:
            if option.text == text:
                option.click()
                # backdrop 사라질 때까지 대기
                try:
                    WebDriverWait(self.driver, 3).until(
                        EC.invisibility_of_element_located(
                            (By.CSS_SELECTOR, ".MuiBackdrop-root")
                        )
                    )
                except Exception:
                    pass
                return
        raise ValueError(f"'{text}' 옵션을 찾을 수 없습니다.")

    def _get_dropdown_options(self, input_name):
        """드롭다운 열고 옵션 목록 읽은 후 첫 번째 옵션 선택으로 닫기"""
        self._open_dropdown(input_name)
        options = self.wait.until(EC.presence_of_all_elements_located(self.DROPDOWN_OPTION))
        texts = [opt.text for opt in options]
        options[0].click()
        try:
            WebDriverWait(self.driver, 3).until_not(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".MuiModal-backdrop"))
            )
        except Exception:
            pass
        return texts

    def clear_topic(self):
        """교육 내용 필드 JS로 강제 초기화"""
        self.driver.execute_script("""
            var input = document.querySelector('input[name="topic"]');
            var nativeInputValueSetter = Object.getOwnPropertyDescriptor(
                window.HTMLInputElement.prototype, 'value').set;
            nativeInputValueSetter.call(input, '');
            input.dispatchEvent(new Event('input', { bubbles: true }));
        """)

    # --- 입력 액션 ---
    def select_school_level(self, level):
        """학교급 선택"""
        self._open_dropdown("school_level")
        self._select_option(level)

    def select_grade(self, grade):
        """학년 선택"""
        self._open_dropdown("school_year")
        self._select_option(grade)

    def select_subject(self, subject):
        """과목 선택"""
        self._open_dropdown("subject")
        self._select_option(subject)

    def enter_topic(self, text):
        """교육 내용 입력 (JS로 초기화 후 입력)"""
        self.driver.execute_script("""
            var input = document.querySelector('input[name="topic"]');
            var setter = Object.getOwnPropertyDescriptor(
                window.HTMLInputElement.prototype, 'value').set;
            setter.call(input, '');
            input.dispatchEvent(new Event('input', { bubbles: true }));
        """)
        if text:
            self.enter_text(self.TOPIC_INPUT, text)

    def select_lesson_number(self, number):
        """수업 차시 선택 (드롭다운)"""
        self._open_dropdown("lesson_number")
        self._select_option(str(number))

    def select_lesson_number_by_keyboard(self, number):
        """수업 차시 키보드 숫자 입력으로 선택"""

        element = self.driver.execute_script("""
            var input = document.querySelector('input[aria-hidden="true"][name="lesson_number"]');
            return input.parentElement.querySelector('[role="combobox"]');
        """)
        element.click()
        self.wait.until(EC.visibility_of_element_located(self.DROPDOWN_LISTBOX))
        ActionChains(self.driver).send_keys(str(number)).send_keys(Keys.RETURN).perform()

    def enter_comment(self, text):
        """기타 요청사항 입력"""
        self.enter_text(self.COMMENT_TEXTAREA, text)

    def select_quick_generation(self):
        """빠른 생성 선택"""
        radio = self.wait.until(EC.presence_of_element_located(self.QUICK_GENERATION))
        self.driver.execute_script("arguments[0].click();", radio)

    def select_accurate_generation(self):
        """정교한 생성 선택"""
        radio = self.wait.until(EC.presence_of_element_located(self.ACCURATE_GENERATION))
        self.driver.execute_script("arguments[0].click();", radio)

    def click_generate(self):
        """생성/다시 생성 버튼 클릭 (팝업 자동 처리)"""
        button = self.wait.until(EC.presence_of_element_located(self.GENERATE_BUTTON))
        self.driver.execute_script("arguments[0].click();", button)
        try:
            dialog_btn = WebDriverWait(self.driver, 3).until(
                EC.element_to_be_clickable(self.REGENERATE_DIALOG_BUTTON)
            )
            dialog_btn.click()
        except TimeoutException:
            pass


    # --- 파일 업로드 ---
    def upload_file_by_click(self, filepath):
        """파일 업로드 (hidden input에 직접 파일 경로 전달)"""
        file_input = self.driver.find_element(*self.FILE_INPUT)
        self.driver.execute_script("arguments[0].style.display = 'block';", file_input)
        file_input.send_keys(filepath)

    def is_upload_successful(self):
        """파일 업로드 성공 여부 확인"""
        try:
            WebDriverWait(self.driver, 5).until(
                EC.presence_of_element_located(
                    self.UPLOAD_SUCCESS
                )
            )
            return True
        except TimeoutException:
            return False

    def upload_file_by_drag_drop(self, filepath):
        """드래그 앤 드롭으로 파일 업로드 (hidden input 방식)
        실제 드래그 앤 드롭 이벤트 대신 hidden file input에 파일 전달하는 방식으로 구현 ***수동 테스트 필요***"""
        file_input = self.driver.find_element(*self.FILE_INPUT)
        self.driver.execute_script(
            "arguments[0].style.display = 'block';", file_input
        )
        file_input.send_keys(filepath)


    def upload_multiple_files_by_drag_drop(self, filepaths):
        """여러 파일 동시 업로드 시도 (다중 업로드 실패 테스트용)"""
        file_input = self.driver.find_element(*self.FILE_INPUT)
        # multiple 속성 강제 추가
        self.driver.execute_script(
            "arguments[0].setAttribute('multiple', '');", file_input
        )
        self.driver.execute_script(
            "arguments[0].style.display = 'block';", file_input
        )
        # 여러 파일 경로를 줄바꿈으로 구분해서 한번에 전달
        file_input.send_keys('\n'.join(filepaths))
        

    def is_upload_failed(self):
        """파일 업로드 실패 여부 확인"""
        try:
            WebDriverWait(self.driver, 5).until(
                EC.presence_of_element_located(
                    self.UPLOAD_FAILED
                )
            )
            return True
        except TimeoutException:
            return False
    
    def click_markdown_download(self):
        """마크다운 다운로드 클릭"""
        element = self.wait.until(EC.element_to_be_clickable(self.MARKDOWN_DOWNLOAD))
        element.click()

    def click_hwp_download(self):
        """HWP 다운로드 클릭"""
        element = self.wait.until(EC.element_to_be_clickable(self.HWP_DOWNLOAD))
        element.click()  

    def wait_for_download(self, download_dir, extension, before_files=None, timeout=30):
        """새 파일이 다운로드 완료될 때까지 대기 후 새로 생긴 파일 목록 반환"""
        before = set(before_files) if before_files else set()
        
        WebDriverWait(self.driver, timeout).until(
            lambda d: (
                len(set(glob.glob(os.path.join(download_dir, f"*.{extension}"))) - before) > 0
                and not glob.glob(os.path.join(download_dir, "*.crdownload"))
                and not glob.glob(os.path.join(download_dir, "*.tmp"))
            )
        )
        new_files = set(glob.glob(os.path.join(download_dir, f"*.{extension}"))) - before
        return list(new_files)

    # --- 상태 확인 (검증용) ---

    def wait_for_generation_complete(self, timeout=180):
        try:
            # 기존 성공 아이콘이 있으면 사라질 때까지 대기 (새 생성 시작 감지)
            try:
                current_icon = self.driver.find_element(*self.RESULT_SUCCESS_ICON)
                WebDriverWait(self.driver, 15).until(
                    EC.staleness_of(current_icon)
                )
            except Exception:
                pass  # 아이콘 없으면 첫 생성

            # 새 성공 아이콘 등장 대기
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located(self.RESULT_SUCCESS_ICON)
            )
            return True
        except TimeoutException:
            return False
        
    def get_result_content(self):
        """생성된 수업지도안 내용 반환"""
        element = self.wait.until(EC.visibility_of_element_located(self.RESULT_CONTENT))
        return element.text

    def is_generate_button_enabled(self):
        """생성 버튼 활성화 여부 확인"""
        button = self.wait.until(EC.presence_of_element_located(self.GENERATE_BUTTON))
        return button.is_enabled()

    def is_generating(self):
        """생성 중 여부 확인 (로딩 스피너로 판단)"""
        try:
            self.driver.find_element(By.CSS_SELECTOR, ".MuiCircularProgress-root")
            return True
        except Exception:
            return False
        

    def _is_dropdown_disabled(self, input_name):
        """드롭다운 비활성화 여부 확인"""
        script = f"return document.querySelector('input[name=\"{input_name}\"]').disabled;"
        return self.driver.execute_script(script)   
    
        
    def is_grade_dropdown_disabled(self):
        """학년 드롭다운 비활성화 여부 확인"""
        return self._is_dropdown_disabled("school_year")

    def is_subject_dropdown_disabled(self):
        """과목 드롭다운 비활성화 여부 확인"""
        return self._is_dropdown_disabled("subject")

    def get_grade_options(self):
        """학년 드롭다운 옵션 목록 반환"""
        return self._get_dropdown_options("school_year")

    def get_subject_options(self):
        """과목 드롭다운 옵션 목록 반환"""
        return self._get_dropdown_options("subject")

    def get_comment_value(self):
        """기타 요청사항 현재 입력값 반환"""
        textarea = self.wait.until(EC.presence_of_element_located(self.COMMENT_TEXTAREA))
        return textarea.get_attribute("value")

    def click_download(self):
        """다운받기 버튼 클릭 (backdrop 우회)"""
        button = self.wait.until(EC.presence_of_element_located(self.DOWNLOAD_BUTTON))
        self.driver.execute_script("arguments[0].click();", button)

    def get_field_validation_message(self, locator):
        """브라우저 기본 유효성 검사 토스트 메시지 반환"""
        element = self.driver.find_element(*locator)
        return self.driver.execute_script("return arguments[0].validationMessage;", element)

    # --- 편의 메서드 ---
    def fill_required_fields(self, school_level="중학교", grade="1학년",
                              subject="국어", topic="테스트 수업 주제",
                              lesson_number="2"):
        """필수 입력 필드 일괄 입력"""
        self.select_school_level(school_level)
        self.select_grade(grade)
        self.select_subject(subject)
        self.enter_topic(topic)
        self.select_lesson_number(lesson_number)
