"""
수업지도안 도구 페이지의 UI 요소와 액션을 정의한 Page Object Model 클래스.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException
from .base_page import BasePage
from .tool_page import ToolPage


class TSPage(BasePage):
    """수업지도안 도구 페이지 조작 및 검증 클래스"""

    TOOL_INDEX = 2
    LESSON_PLAN_URL = "https://qaproject.elice.io/ai-helpy-chat/tools/b641b251-ecad-4cf7-8375-4b87efa281e9"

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

    # --- 파일 업로드 Locators ---
    FILE_DROPZONE       = (By.CSS_SELECTOR, "[data-part='dropzone']")
    FILE_INPUT          = (By.CSS_SELECTOR, "input[type='file']")  # ⚠️ 확인 필요

    # --- 생성 결과 Locators ---
    RESULT_PANEL        = (By.CSS_SELECTOR, "[data-panel='output']")
    RESULT_SUCCESS_ICON = (By.CSS_SELECTOR, "[data-testid='circle-checkIcon']")
    RESULT_CONTENT      = (By.CSS_SELECTOR, ".elice-aichat__markdown")
    DOWNLOAD_BUTTON     = (By.CSS_SELECTOR, "button[type='button'][class*='MuiButton-colorInherit']")  # ⚠️ 확인 필요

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
    def _open_dropdown(self, input_name):
        """MUI Select 드롭다운 열기 (name 속성으로 찾기)"""
        self.driver.execute_script("""
            var input = document.querySelector('input[name="' + arguments[0] + '"]');
            var combobox = input.parentElement.querySelector('[role="combobox"]');
            combobox.click();
        """, input_name)
        self.wait.until(EC.visibility_of_element_located(self.DROPDOWN_LISTBOX))

    def _select_option(self, text):
        """열린 드롭다운에서 텍스트로 옵션 선택"""
        options = self.wait.until(EC.presence_of_all_elements_located(self.DROPDOWN_OPTION))
        for option in options:
            if option.text == text:
                option.click()
                return
        raise ValueError(f"'{text}' 옵션을 찾을 수 없습니다.")

    def _get_dropdown_options(self, input_name):
        """드롭다운 전체 옵션 목록 반환"""
        self._open_dropdown(input_name)
        options = self.wait.until(EC.presence_of_all_elements_located(self.DROPDOWN_OPTION))
        texts = [opt.text for opt in options]
        self.driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
        return texts

    def _is_dropdown_disabled(self, input_name):
        """MUI Select 드롭다운 비활성화 여부 확인"""
        return self.driver.execute_script("""
            var input = document.querySelector('input[name="' + arguments[0] + '"]');
            var combobox = input.parentElement.querySelector('[role="combobox"]');
            return combobox.getAttribute('aria-disabled') === 'true';
        """, input_name)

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
        """교육 내용(주제) 입력"""
        self.enter_text(self.TOPIC_INPUT, text)

    def select_lesson_number(self, number):
        """수업 차시 선택 (드롭다운)"""
        self._open_dropdown("lesson_number")
        self._select_option(str(number))

    def select_lesson_number_by_keyboard(self, number):
        """수업 차시를 키보드 숫자 입력으로 선택"""
        self.driver.execute_script("""
            var input = document.querySelector('input[name="lesson_number"]');
            var combobox = input.parentElement.querySelector('[role="combobox"]');
            combobox.focus();
            combobox.click();
        """)
        self.wait.until(EC.visibility_of_element_located(self.DROPDOWN_LISTBOX))
        combobox = self.driver.execute_script("""
            var input = document.querySelector('input[name="lesson_number"]');
            return input.parentElement.querySelector('[role="combobox"]');
        """)
        combobox.send_keys(str(number), Keys.RETURN)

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
        """생성/다시 생성 버튼 클릭"""
        self.click(self.GENERATE_BUTTON)

    # --- 파일 업로드 ---
    def upload_file_by_click(self, filepath):
        """클릭하여 파일 업로드 (hidden input에 직접 파일 경로 전달)"""
        file_input = self.wait.until(EC.presence_of_element_located(self.FILE_INPUT))
        file_input.send_keys(filepath)

    def upload_file_by_drag_drop(self, filepath):
        """드래그 앤 드롭으로 파일 업로드"""
        dropzone = self.wait.until(EC.visibility_of_element_located(self.FILE_DROPZONE))
        self.driver.execute_script("""
            var dropzone = arguments[0];
            var fileName = arguments[1].split('\\\\').pop().split('/').pop();
            var blob = new Blob(['test'], { type: 'application/octet-stream' });
            var file = new File([blob], fileName);
            var dataTransfer = new DataTransfer();
            dataTransfer.items.add(file);
            var event = new DragEvent('drop', { dataTransfer: dataTransfer, bubbles: true });
            dropzone.dispatchEvent(event);
        """, dropzone, filepath)

    # --- 상태 확인 (검증용) ---
    def is_generation_complete(self):
        """생성 완료 여부 확인 (성공 아이콘 등장)"""
        try:
            self.wait.until(EC.visibility_of_element_located(self.RESULT_SUCCESS_ICON))
            return True
        except TimeoutException:
            return False

    def wait_for_generation_complete(self, timeout=120):
        """수업지도안 생성 완료까지 대기 (최대 timeout초)"""
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located(self.RESULT_SUCCESS_ICON)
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
        """생성 중 여부 확인 (버튼 비활성화 상태)"""
        button = self.wait.until(EC.presence_of_element_located(self.GENERATE_BUTTON))
        return not button.is_enabled()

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
        """다운받기 버튼 클릭"""
        self.click(self.DOWNLOAD_BUTTON)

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
