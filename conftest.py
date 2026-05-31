<<<<<<< HEAD
"""
프로젝트 전역에서 사용되는 Pytest Fixture 설정 파일.
WebDriver 초기화, 공통 환경 변수 관리, Jira/Allure 후처리 담당.
"""

import pytest
import allure
import requests
import json
import re
import os
import logging
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException
from requests.auth import HTTPBasicAuth
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.login_page import LoginPage
from pages.signup_page import SignupPage
from pages.tool_behavior_page import ToolBehaviorPage

# .env 파일을 읽어서 OS 환경 변수로 메모리에 로드합니다. (로컬에서만 사용)
load_dotenv()

# 로거 설정
logger = logging.getLogger(__name__)

####### [참고] WebDriver 매니저 관련 설명
# webdriver_manager 사용 여부는 프로젝트 상황에 따라 다릅니다.
# Selenium 4.6+ 부터는 Selenium Manager가 내장되어서 chromedriver를 자동 관리하지만, 명시적으로 webdriver_manager를 사용할 수도 있습니다.
# 과거에 ChromeDriver를 직접 설치/버전관리해야 했을 때 많이 사용했습니다.
# 실무에서도 최근에는 보통 제거하는 추세입다만 아직 아래 경우에는 webdriver_manager를 쓰기도 합니다.
#  - 회사 내부망이라 Selenium Manager 다운로드 차단
#  - 특정 ChromeDriver 버전 고정 필요
#  - CI/CD 환경에서 드라이버 버전 통제 필요
#  - 오래된 Selenium 버전 유지 프로젝트
# from webdriver_manager.chrome import ChromeDriverManager # pip install webdriver-manager 필요
####### 그래서 요즘은 대부분 아래처럼만 씁니다.
from selenium import webdriver

# =========================================================
# [1] 테스트 기본 정보 및 보안 설정
# =========================================================
BASE_UI_URL = "https://qaproject-temp.app.elice.io/ai-helpy-chat"
BASE_API_URL = "https://dev-v2-community-api.dev.elicer.io"

TEST_USER = {
    "id": os.getenv("TEST_USER_ID"), # 환경 변수에 설정 - HelpyChat 아이디
    "pw": os.getenv("TEST_USER_PW")  # 환경 변수에 설정 - HelpyChat 비밀번호
}

JIRA_URL = os.getenv("JIRA_BASE_URL")            # 환경변수에 설정 - Jira 주소
JIRA_EMAIL = os.getenv("JIRA_EMAIL")             # 환경변수에 설정 - Jira 이메일
JIRA_API_TOKEN = os.getenv("JIRA_API_TOKEN")     # 환경변수에 설정 - Jira API 토큰
JIRA_PROJECT_KEY = os.getenv("JIRA_PROJECT_KEY") # 환경변수에 설정 - 티켓을 생성할 프로젝트 키


# =========================================================
# [2] UI 자동화 관련 Fixture: WebDriver
# =========================================================
@pytest.fixture(scope="function")
def driver():
    """
    각 테스트 함수마다 Selenium WebDriver를 초기화하고 브라우저 세션을 시작함.
    테스트 종료 후 브라우저를 닫음(Teardown).
    """
    download_dir = os.path.abspath("test_results_file")
    os.makedirs(download_dir, exist_ok=True)
    options = Options()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    options.add_experimental_option("prefs", {
        "download.default_directory": download_dir,
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
    })
    # options.add_argument("--headless")  # CI/CD 환경용 - Jenkins 등 서버 (GUI 없이) 실행 시 활성화

    ####### [참고] WebDriver 매니저 관련 설명
    # WebDriver 매니저를 통해 드라이버 자동 설치 및 실행
    # from selenium.webdriver.chrome.service import Service
    # driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    # driver.implicitly_wait(10)
    ####### 그래서 요즘은 대부분 아래처럼만 씁니다.
    driver = webdriver.Chrome(options=options)

    yield driver
    driver.quit()

# =========================================================
# [3] API 자동화 관련 Fixture: 인증 토큰 및 세션
# =========================================================
@pytest.fixture(scope="session")
def auth_token():
    """테스트 세션 시작 시 단 한 번 로그인하여 API 인증용 Bearer 토큰 획득."""
    login_url = f"{BASE_API_URL}/login"  # 실제 API 명세의 로그인 엔드포인트 확인 필요 (가정)
    payload = {
        "username": TEST_USER["id"],
        "password": TEST_USER["pw"]
    }
    # 실제 환경에서는 명세서에 따라 data(form-data) 또는 json 형식을 선택.
    response = requests.post(login_url, data=payload)
    if response.status_code == 200:
        return response.json().get("access_token")
    else:
        # 로그인 실패 시 테스트 중단을 위해 예외 발생
        # (만약 로그인 API가 아직 미구현이라면 수동으로 토큰을 입력하도록 유도 가능)
        pytest.fail(f"로그인 실패! 상태 코드: {response.status_code}")

@pytest.fixture(scope="function")
def api_session(auth_token):
    """인증 헤더가 포함된 requests.Session 객체를 제공함."""
    session = requests.Session()
    session.headers.update({
        "Authorization": f"Bearer {auth_token}",
        "Content-Type": "application/json",
        "x-elice-org-name-short": "elice"  # 명세서에 포함된 필수 헤더 예시
    })
    yield session
    session.close()

# =========================================================
# [4] 공통 환경 설정 Fixture
# =========================================================
@pytest.fixture
def base_url():
    return BASE_UI_URL

@pytest.fixture
def api_base_url():
    return BASE_API_URL

@pytest.fixture
def test_user():
    return TEST_USER

# =========================================================
# [5] 사전 조건(Pre-condition) 특화 Fixture
# =========================================================
@pytest.fixture(scope="function")
def logged_in_driver(driver, base_url, test_user):
    """UI 로그인이 완료된 상태의 WebDriver를 제공."""
    login_page = LoginPage(driver, base_url)
    signup_page = SignupPage(driver)
    
    # 1. 헬피챗 접속 및 로그인
    login_page.open()
    login_page.login(test_user["id"], test_user["pw"])
    
    # 2. 온보딩 예외 처리
    try:
        signup_page.agree_and_submit()
    except TimeoutException:
        pass
        
    # 3. 로그인 성공 검증 (실패 시 여기서 테스트 중단)
    assert login_page.is_login_successful() is True, "Fixture 사전 조건 설정 실패: 로그인 불가"
    return driver # 로그인이 완료된 브라우저 객체를 반환

# =========================================================
# [6] 사전 조건(Pre-condition) 특화 Fixture
# API 쿠키 인젝션 기반 빠른 로그인
# =========================================================
# @pytest.fixture(scope="function")
# def logged_in_driver(driver, base_url, auth_token):
#     """
#     [사전 조건: API 쿠키 인젝션 기반 빠른 로그인]
#     UI 로딩을 기다리지 않고, API로 발급받은 세션 토큰을 브라우저 쿠키에 직접 주입하여
#     0.1초 만에 로그인된 상태로 만듬.
#     """
#     # 1. 쿠키를 세팅하려면 먼저 해당 도메인에 한 번 접속해야 함.
#     # 로그인 화면으로 리다이렉트 되더라도 일단 접속.
#     driver.get(base_url)
    
#     # 2. 브라우저 쿠키에 API로 받아온 토큰(auth_token)을 직접 주입함.
#     # Key 이름 'eliceSessionKey'를 사용.
#     driver.add_cookie({
#         "name": "eliceSessionKey",
#         "value": auth_token,
#         "domain": ".elice.io" # 쿠키 탭에 명시된 도메인
#     })
    
#     # 3. 쿠키 주입 후, 우리가 진짜로 테스트할 메인 채팅 화면으로 이동.
#     # 브라우저는 방금 넣은 쿠키를 서버로 보내므로, 서버는 "아, 로그인된 유저구나!" 하고 통과시킴.
#     driver.get(f"{base_url}/ai-helpy-chat")
    
#     # 4. (선택) 최초 로그인 계정일 경우 온보딩(약관 동의) 화면이 뜰 수 있으므로 기존 예외 처리는 유지.
#     from selenium.common.exceptions import TimeoutException
#     from pages.signup_page import SignupPage
    
#     signup_page = SignupPage(driver)
#     try:
#         signup_page.agree_and_submit()
#     except TimeoutException:
#         pass # 이미 약관 동의를 한 기존 계정은 스킵
        
#     return driver


# =========================================================
# [7] Jira API 연동 헬퍼 함수
# =========================================================
def create_jira_bug_ticket(summary, description):
    """Jira REST API를 호출하여 버그 이슈를 자동 생성하고 이슈 키를 반환."""
    url = f"{JIRA_URL}/rest/api/2/issue"
    auth = HTTPBasicAuth(JIRA_EMAIL, JIRA_API_TOKEN)
    headers = {"Accept": "application/json", "Content-Type": "application/json"}
    
    # Jira 티켓 생성 규격(Payload)
    payload = json.dumps({
        "fields": {
            "project": {"key": JIRA_PROJECT_KEY},
            "summary": summary,
            "description": description,
            "issuetype": {"name": "Bug"}, # Jira에 'Bug' 또는 '버그' 이슈 타입이 존재해야 함
            "labels": ["Automation", "UI-Test"]
        }
    })

    try:
        response = requests.post(url, data=payload, headers=headers, auth=auth)
        if response.status_code == 201:
            issue_key = response.json().get("key")
            logger.info(f"🚨 [JIRA 연동 성공] 티켓 자동 생성 완료: {JIRA_URL}/browse/{issue_key}")
            return issue_key # 스크린샷 첨부를 위해 생성된 티켓 번호를 반환
        else:
            logger.error(f"❌ [JIRA 연동 실패] 응답 코드: {response.status_code}, 상세: {response.text}")
            return None
    except Exception as e:
        logger.error(f"❌ [JIRA 통신 에러] API 호출 중 문제가 발생했습니다: {e}")
        return None

def attach_image_to_jira(issue_key, image_bytes):
    """생성된 Jira 이슈에 스크린샷 이미지를 직접 첨부합니다."""
    url = f"{JIRA_URL}/rest/api/2/issue/{issue_key}/attachments"
    auth = HTTPBasicAuth(JIRA_EMAIL, JIRA_API_TOKEN)
    # Jira 첨부파일 API의 핵심: 이 헤더가 없으면 무조건 404 에러가 납니다!
    headers = {"X-Atlassian-Token": "no-check"}
    # 메모리에 있는 스크린샷 데이터(image_bytes)를 파일 형태로 포장해서 전송
    files = {"file": ("error_screenshot.png", image_bytes, "image/png")}
    
    try:
        response = requests.post(url, headers=headers, auth=auth, files=files)
        if response.status_code == 200:
            logger.info(f"📎 [JIRA 첨부 성공] 스크린샷 이미지가 티켓에 정상 업로드되었습니다.")
        else:
            logger.error(f"❌ [JIRA 첨부 실패] 상태 코드: {response.status_code}, 상세: {response.text}")
    except Exception as e:
        logger.error(f"❌ [JIRA 첨부 에러] {e}")

# =========================================================
# [8] Pytest Hook: 테스트 실패 감지 및 후처리 (Allure + Jira)
# =========================================================
@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """테스트 실패 시 Allure 및 Jira에 스크린샷과 로그를 전송."""
    outcome = yield
    rep = outcome.get_result()
    
    # 테스트 실행(call) 중 실패(failed)한 경우에만 동작
    if rep.when == "call" and rep.failed:
        # 1. WebDriver 객체 가져오기
        driver = item.funcargs.get("driver") or item.funcargs.get("logged_in_driver")
        
        if driver:
            # 2. 스크린샷을 찍어서 변수(바이트 데이터)에 저장
            screenshot_bytes = driver.get_screenshot_as_png()

            # 3. Allure 리포트용 스크린샷 첨부
            allure.attach(
                screenshot_bytes,
                name="Failure_Screenshot",
                attachment_type=allure.attachment_type.PNG
            )
            
            # 4. 에러 메시지 추출 및 외계어(ANSI 색상 코드) 제거
            test_name = item.name
            raw_error = str(call.excinfo.value) if call.excinfo else "알 수 없는 에러"
            # 터미널 색상 코드를 깔끔하게 지워주는 정규표현식
            clean_error_message = re.sub(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])', '', raw_error)
            
            # 5. Jira 티켓 제목 및 내용 구성
            # CI/CD 서버(Jenkins 등)에서 주입해 주는 환경 변수를 가져옴. 로컬일 경우 기본 텍스트 출력.
            # report_url = os.getenv("ALLURE_REPORT_URL", "로컬 실행 (URL 없음)")

            summary = f"[자동화 버그] {test_name} 테스트 실패"
            description = (
                f"UI 자동화 테스트 실행 중 결함이 발견되었습니다.\n\n"
                f"* 🌐 실행 환경:* Chrome / Base URL: {item.funcargs.get('base_url', BASE_UI_URL)}\n"
                f"* 📝 테스트 케이스:* {test_name}\n\n"
                f"*🚨 발생한 에러 메시지:*\n"
                f"{{code:python}}\n{clean_error_message}\n{{code}}\n\n" # Jira 코드블록 적용
                f"자세한 화면 캡처는 본 티켓의 *첨부파일*을 확인해 주세요."
                #f"📊 *Allure - 자세한 화면 캡처 및 로그 확인:* [{report_url}|{report_url}]"
            )
            

            #5. Jira 환경변수가 설정된 경우에만 티켓 생성 (비활성화 시 아래 주석 유지)
            # if all([JIRA_URL, JIRA_EMAIL, JIRA_API_TOKEN, JIRA_PROJECT_KEY]):
            #     issue_key = create_jira_bug_ticket(summary, description)

            # #6. 티켓 생성이 성공했다면 스크린샷 첨부
            # if issue_key:
            #     attach_image_to_jira(issue_key, screenshot_bytes)
            # else:
            #     logger.info("[JIRA 스킵] 환경변수 미설정 - 로컬 실행으로 간주하여 티켓을 생성하지 않습니다.")

=======
"""
프로젝트 전역에서 사용되는 Pytest Fixture 설정 파일.
WebDriver 초기화, 공통 환경 변수 관리, Jira/Allure 후처리 담당.
"""

import pytest
import allure
import requests
import json
import re
import os
import logging
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException
from requests.auth import HTTPBasicAuth
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.login_page import LoginPage
from pages.signup_page import SignupPage
from pages.tool_behavior_page import ToolBehaviorPage
from dotenv import load_dotenv

# 로거 설정
logger = logging.getLogger(__name__)

####### [참고] WebDriver 매니저 관련 설명
# webdriver_manager 사용 여부는 프로젝트 상황에 따라 다릅니다.
# Selenium 4.6+ 부터는 Selenium Manager가 내장되어서 chromedriver를 자동 관리하지만, 명시적으로 webdriver_manager를 사용할 수도 있습니다.
# 과거에 ChromeDriver를 직접 설치/버전관리해야 했을 때 많이 사용했습니다.
# 실무에서도 최근에는 보통 제거하는 추세입다만 아직 아래 경우에는 webdriver_manager를 쓰기도 합니다.
#  - 회사 내부망이라 Selenium Manager 다운로드 차단
#  - 특정 ChromeDriver 버전 고정 필요
#  - CI/CD 환경에서 드라이버 버전 통제 필요
#  - 오래된 Selenium 버전 유지 프로젝트
# from webdriver_manager.chrome import ChromeDriverManager # pip install webdriver-manager 필요
####### 그래서 요즘은 대부분 아래처럼만 씁니다.
from selenium import webdriver

# =========================================================
# [1] 테스트 기본 정보 및 보안 설정
# =========================================================
load_dotenv()  # Jira 환경변수용
BASE_UI_URL = "https://qaproject-temp.app.elice.io/ai-helpy-chat"
BASE_API_URL = "https://dev-v2-community-api.dev.elicer.io"

def _load_account():
    """account.json 파일을 로드하여 반환

    valid_id: 로그인할 아이디
    valid_password: 로그인할 비밀번호
    valid_name: 회원가입 테스트용 이름
    unregistered_id: 가입 안 한 아이디
    signup_test_id: 회원가입, 회원탈퇴 테스트때 사용할 아이디
    lock_test_id: 로그인 5분 제한 테스트때 사용할 아이디
    lock_test_password: 로그인 5분 제한 테스트때 사용할 비밀번호
    test_id: 이메일 형식 검사용 아이디
    
    """
    if os.getenv("CI"):
        return {
            "valid_id":           os.getenv("VALID_ID"),
            "valid_password":     os.getenv("VALID_PASSWORD"),
            "valid_name":         os.getenv("VALID_NAME"),
            "unregistered_id":    os.getenv("UNREGISTERED_ID"),
            "signup_test_id":     os.getenv("SIGNUP_TEST_ID"),
            "lock_test_id":       os.getenv("LOCK_TEST_ID"),
            "lock_test_password": os.getenv("LOCK_TEST_PASSWORD"),
            "test_id":            os.getenv("TEST_ID"),
        }
    json_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "account.json")
    with open(json_path, encoding="utf-8") as f:
        return json.load(f)

_ACCOUNT = _load_account()

TEST_USER = {
    "id": _ACCOUNT["valid_id"],
    "pw": _ACCOUNT["valid_password"]
}

JIRA_URL = os.getenv("JIRA_BASE_URL")            # 환경변수에 설정 - Jira 주소
JIRA_EMAIL = os.getenv("JIRA_EMAIL")             # 환경변수에 설정 - Jira 이메일
JIRA_API_TOKEN = os.getenv("JIRA_API_TOKEN")     # 환경변수에 설정 - Jira API 토큰
JIRA_PROJECT_KEY = os.getenv("JIRA_PROJECT_KEY") # 환경변수에 설정 - 티켓을 생성할 프로젝트 키


# =========================================================
# [2] UI 자동화 관련 Fixture: WebDriver
# =========================================================
@pytest.fixture(scope="function")
def driver():
    """
    각 테스트 함수마다 Selenium WebDriver를 초기화하고 브라우저 세션을 시작함.
    테스트 종료 후 브라우저를 닫음(Teardown).
    """
    download_dir = os.path.abspath("test_results_file")
    os.makedirs(download_dir, exist_ok=True)
    options = Options()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-extensions")
    options.add_experimental_option("prefs", {
        "download.default_directory": download_dir,
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
    })

    # CI/CD 환경용 - Jenkins 등 서버 (GUI 없이) 실행 시 활성화
    if os.getenv("CI"):
        options.add_argument("--headless")

    ####### [참고] WebDriver 매니저 관련 설명
    # WebDriver 매니저를 통해 드라이버 자동 설치 및 실행
    # from selenium.webdriver.chrome.service import Service
    # driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    # driver.implicitly_wait(10)
    ####### 그래서 요즘은 대부분 아래처럼만 씁니다.
    driver = webdriver.Chrome(options=options)

    yield driver
    driver.quit()

# =========================================================
# [3] API 자동화 관련 Fixture: 인증 토큰 및 세션
# =========================================================
@pytest.fixture(scope="session")
def auth_token():
    """테스트 세션 시작 시 단 한 번 로그인하여 API 인증용 Bearer 토큰 획득."""
    login_url = f"{BASE_API_URL}/login"  # 실제 API 명세의 로그인 엔드포인트 확인 필요 (가정)
    payload = {
        "username": TEST_USER["id"],
        "password": TEST_USER["pw"]
    }
    # 실제 환경에서는 명세서에 따라 data(form-data) 또는 json 형식을 선택.
    response = requests.post(login_url, data=payload)
    if response.status_code == 200:
        return response.json().get("access_token")
    else:
        # 로그인 실패 시 테스트 중단을 위해 예외 발생
        # (만약 로그인 API가 아직 미구현이라면 수동으로 토큰을 입력하도록 유도 가능)
        pytest.fail(f"로그인 실패! 상태 코드: {response.status_code}")

@pytest.fixture(scope="function")
def api_session(auth_token):
    """인증 헤더가 포함된 requests.Session 객체를 제공함."""
    session = requests.Session()
    session.headers.update({
        "Authorization": f"Bearer {auth_token}",
        "Content-Type": "application/json",
        "x-elice-org-name-short": "elice"  # 명세서에 포함된 필수 헤더 예시
    })
    yield session
    session.close()

# =========================================================
# [4] 공통 환경 설정 Fixture
# =========================================================
@pytest.fixture
def base_url():
    return BASE_UI_URL

@pytest.fixture
def api_base_url():
    return BASE_API_URL

@pytest.fixture
def test_user():
    return TEST_USER

@pytest.fixture(scope="session")
def test_data():
    """account.json 전체 데이터를 반환 (테스트에서 계정 정보 사용)"""
    return _ACCOUNT

# =========================================================
# [5] 사전 조건(Pre-condition) 특화 Fixture
# =========================================================
@pytest.fixture(scope="function")
def logged_in_driver(driver, base_url, test_user):
    """UI 로그인이 완료된 상태의 WebDriver를 제공."""
    login_page = LoginPage(driver, base_url)
    signup_page = SignupPage(driver)
    
    # 1. 헬피챗 접속 및 로그인
    login_page.open()
    login_page.login(test_user["id"], test_user["pw"])
    
    # 2. 온보딩 예외 처리
    try:
        signup_page.agree_and_submit()
    except TimeoutException:
        pass
        
    # 3. 로그인 성공 검증 (실패 시 여기서 테스트 중단)
    assert login_page.is_login_successful() is True, "Fixture 사전 조건 설정 실패: 로그인 불가"
    return driver # 로그인이 완료된 브라우저 객체를 반환

# =========================================================
# [6] 사전 조건(Pre-condition) 특화 Fixture
# API 쿠키 인젝션 기반 빠른 로그인
# =========================================================
# @pytest.fixture(scope="function")
# def logged_in_driver(driver, base_url, auth_token):
#     """
#     [사전 조건: API 쿠키 인젝션 기반 빠른 로그인]
#     UI 로딩을 기다리지 않고, API로 발급받은 세션 토큰을 브라우저 쿠키에 직접 주입하여
#     0.1초 만에 로그인된 상태로 만듬.
#     """
#     # 1. 쿠키를 세팅하려면 먼저 해당 도메인에 한 번 접속해야 함.
#     # 로그인 화면으로 리다이렉트 되더라도 일단 접속.
#     driver.get(base_url)
    
#     # 2. 브라우저 쿠키에 API로 받아온 토큰(auth_token)을 직접 주입함.
#     # Key 이름 'eliceSessionKey'를 사용.
#     driver.add_cookie({
#         "name": "eliceSessionKey",
#         "value": auth_token,
#         "domain": ".elice.io" # 쿠키 탭에 명시된 도메인
#     })
    
#     # 3. 쿠키 주입 후, 우리가 진짜로 테스트할 메인 채팅 화면으로 이동.
#     # 브라우저는 방금 넣은 쿠키를 서버로 보내므로, 서버는 "아, 로그인된 유저구나!" 하고 통과시킴.
#     driver.get(f"{base_url}/ai-helpy-chat")
    
#     # 4. (선택) 최초 로그인 계정일 경우 온보딩(약관 동의) 화면이 뜰 수 있으므로 기존 예외 처리는 유지.
#     from selenium.common.exceptions import TimeoutException
#     from pages.signup_page import SignupPage
    
#     signup_page = SignupPage(driver)
#     try:
#         signup_page.agree_and_submit()
#     except TimeoutException:
#         pass # 이미 약관 동의를 한 기존 계정은 스킵
        
#     return driver


# =========================================================
# [7] Jira API 연동 헬퍼 함수
# =========================================================
def is_duplicate_jira_ticket(summary):
    url = f"{JIRA_URL}/rest/api/3/search/jql"
    auth = HTTPBasicAuth(JIRA_EMAIL, JIRA_API_TOKEN)
    clean_summary = re.sub(r'[\"\[\]\{\}\(\)]', '', summary)
    query = {
        "jql": f'project={JIRA_PROJECT_KEY} AND summary~"{clean_summary}" AND statusCategory != Done',
        "maxResults": 1,
        "fields": ["summary", "key"] 
    }
    try:
        response = requests.get(url, params=query, auth=auth)
        data = response.json()
        issues = data.get("issues", [])
        total = len(issues)
        logger.info(f"[JIRA 중복 체크] summary: {clean_summary}, 결과: {total}건")
        return issues[0].get("key") if issues else None  # ← None 또는 키 반환
    except Exception as e:
        logger.error(f"[JIRA 중복 체크 에러] {e}")
        return None
    
def create_jira_bug_ticket(summary, description):
    """Jira REST API를 호출하여 버그 이슈를 자동 생성하고 이슈 키를 반환."""
    url = f"{JIRA_URL}/rest/api/2/issue"
    auth = HTTPBasicAuth(JIRA_EMAIL, JIRA_API_TOKEN)
    headers = {"Accept": "application/json", "Content-Type": "application/json"}
    
    # Jira 티켓 생성 규격(Payload)
    payload = json.dumps({
        "fields": {
            "project": {"key": JIRA_PROJECT_KEY},
            "summary": summary,
            "description": description,
            "issuetype": {"name": "버그"}, 
            "labels": ["Automation", "UI-Test"]
        }
    })

    try:
        response = requests.post(url, data=payload, headers=headers, auth=auth)
        if response.status_code == 201:
            issue_key = response.json().get("key")
            logger.info(f"🚨 [JIRA 연동 성공] 티켓 자동 생성 완료: {JIRA_URL}/browse/{issue_key}")
            return issue_key # 스크린샷 첨부를 위해 생성된 티켓 번호를 반환
        else:
            logger.error(f"❌ [JIRA 연동 실패] 응답 코드: {response.status_code}, 상세: {response.text}")
            return None
    except Exception as e:
        logger.error(f"❌ [JIRA 통신 에러] API 호출 중 문제가 발생했습니다: {e}")
        return None

def attach_image_to_jira(issue_key, image_bytes):
    """생성된 Jira 이슈에 스크린샷 이미지를 직접 첨부합니다."""
    url = f"{JIRA_URL}/rest/api/2/issue/{issue_key}/attachments"
    auth = HTTPBasicAuth(JIRA_EMAIL, JIRA_API_TOKEN)
    # Jira 첨부파일 API의 핵심: 이 헤더가 없으면 무조건 404 에러가 납니다!
    headers = {"X-Atlassian-Token": "no-check"}
    # 메모리에 있는 스크린샷 데이터(image_bytes)를 파일 형태로 포장해서 전송
    files = {"file": ("error_screenshot.png", image_bytes, "image/png")}
    
    try:
        response = requests.post(url, headers=headers, auth=auth, files=files)
        if response.status_code == 200:
            logger.info(f"📎 [JIRA 첨부 성공] 스크린샷 이미지가 티켓에 정상 업로드되었습니다.")
        else:
            logger.error(f"❌ [JIRA 첨부 실패] 상태 코드: {response.status_code}, 상세: {response.text}")
    except Exception as e:
        logger.error(f"❌ [JIRA 첨부 에러] {e}")

def is_duplicate_gitlab_issue(summary):
    """동일한 제목의 GitLab 이슈가 있는지 확인"""
    GITLAB_URL = os.getenv("CI_SERVER_URL")
    PROJECT_ID = os.getenv("CI_PROJECT_ID")
    GITLAB_TOKEN = os.getenv("GITLAB_ISSUE_TOKEN")

    url = f"{GITLAB_URL}/api/v4/projects/{PROJECT_ID}/issues"
    headers = {"PRIVATE-TOKEN": GITLAB_TOKEN}
    params = {
        "search": summary,
        "state": "opened",
        "per_page": 1
    }
    try:
        response = requests.get(url, headers=headers, params=params)
        issues = response.json()
        total = len(issues)
        logger.info(f"[GitLab 중복 체크] 결과: {total}건")
        return total > 0
    except Exception as e:
        logger.error(f"[GitLab 중복 체크 에러] {e}")
        return False

def create_gitlab_issue(summary, description):
    """GitLab 이슈 자동 생성"""
    GITLAB_URL = os.getenv("CI_SERVER_URL")
    PROJECT_ID = os.getenv("CI_PROJECT_ID")
    GITLAB_TOKEN = os.getenv("GITLAB_ISSUE_TOKEN")

    url = f"{GITLAB_URL}/api/v4/projects/{PROJECT_ID}/issues"
    headers = {"PRIVATE-TOKEN": GITLAB_TOKEN}
    payload = {
        "title": summary,
        "description": description,
        "labels": "bug,automation"
    }
    try:
        response = requests.post(url, headers=headers, json=payload)
        if response.status_code == 201:
            issue_url = response.json().get("web_url")
            logger.info(f"🚨 [GitLab 이슈 생성] {issue_url}")
        else:
            logger.error(f"❌ [GitLab 이슈 실패] {response.status_code}")
    except Exception as e:
        logger.error(f"❌ [GitLab 이슈 에러] {e}")



def add_jira_comment(issue_key, comment):
    """기존 Jira 티켓에 댓글 추가"""
    url = f"{JIRA_URL}/rest/api/2/issue/{issue_key}/comment"
    auth = HTTPBasicAuth(JIRA_EMAIL, JIRA_API_TOKEN)
    headers = {"Accept": "application/json", "Content-Type": "application/json"}
    payload = json.dumps({"body": comment})
    try:
        response = requests.post(url, data=payload, headers=headers, auth=auth)
        if response.status_code == 201:
            logger.info(f"💬 [JIRA 댓글 추가] {JIRA_URL}/browse/{issue_key}")
        else:
            logger.error(f"❌ [JIRA 댓글 실패] {response.status_code}")
    except Exception as e:
        logger.error(f"❌ [JIRA 댓글 에러] {e}")

def get_duplicate_gitlab_issue_id(summary):
    """중복 GitLab 이슈 ID 반환"""
    GITLAB_URL = os.getenv("CI_SERVER_URL")
    PROJECT_ID = os.getenv("CI_PROJECT_ID")
    GITLAB_TOKEN = os.getenv("GITLAB_ISSUE_TOKEN")
    url = f"{GITLAB_URL}/api/v4/projects/{PROJECT_ID}/issues"
    headers = {"PRIVATE-TOKEN": GITLAB_TOKEN}
    params = {"search": summary, "state": "opened", "per_page": 1}
    try:
        response = requests.get(url, headers=headers, params=params)
        issues = response.json()
        return issues[0]["iid"] if issues else None
    except Exception as e:
        logger.error(f"❌ [GitLab 이슈 조회 에러] {e}")
        return None

def add_gitlab_comment(issue_id, comment):
    """기존 GitLab 이슈에 댓글 추가"""
    GITLAB_URL = os.getenv("CI_SERVER_URL")
    PROJECT_ID = os.getenv("CI_PROJECT_ID")
    GITLAB_TOKEN = os.getenv("GITLAB_ISSUE_TOKEN")
    url = f"{GITLAB_URL}/api/v4/projects/{PROJECT_ID}/issues/{issue_id}/notes"
    headers = {"PRIVATE-TOKEN": GITLAB_TOKEN}
    try:
        response = requests.post(url, headers=headers, json={"body": comment})
        if response.status_code == 201:
            logger.info(f"💬 [GitLab 댓글 추가] 이슈 #{issue_id}")
        else:
            logger.error(f"❌ [GitLab 댓글 실패] {response.status_code}")
    except Exception as e:
        logger.error(f"❌ [GitLab 댓글 에러] {e}")

# =========================================================
# [8] Pytest Hook: 테스트 실패 감지 및 후처리 (Allure + Jira)
# =========================================================
@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """테스트 실패 시 Allure 및 Jira에 스크린샷과 로그를 전송."""
    outcome = yield
    rep = outcome.get_result()
    
    # 테스트 실행(call) 중 실패(failed)한 경우에만 동작
    if rep.when == "call" and rep.failed:
        # 1. WebDriver 객체 가져오기
        driver = item.funcargs.get("driver") or item.funcargs.get("logged_in_driver")
        
        if driver:
            # 2. 스크린샷을 찍어서 변수(바이트 데이터)에 저장
            screenshot_bytes = driver.get_screenshot_as_png()

            # 3. Allure 리포트용 스크린샷 첨부
            allure.attach(
                screenshot_bytes,
                name="Failure_Screenshot",
                attachment_type=allure.attachment_type.PNG
            )
            
            # 4. 에러 메시지 추출 및 외계어(ANSI 색상 코드) 제거
            test_name = item.name
            raw_error = str(call.excinfo.value) if call.excinfo else "알 수 없는 에러"
            # 터미널 색상 코드를 깔끔하게 지워주는 정규표현식
            clean_error_message = re.sub(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])', '', raw_error)
            
            # 5. Jira 티켓 제목 및 내용 구성
            # CI/CD 서버(Jenkins 등)에서 주입해 주는 환경 변수를 가져옴. 로컬일 경우 기본 텍스트 출력.
            # report_url = os.getenv("ALLURE_REPORT_URL", "로컬 실행 (URL 없음)")

            
            triggered_by = os.getenv("GITLAB_USER_NAME", "로컬 실행")
            triggered_email = os.getenv("GITLAB_USER_EMAIL", "")
            commit_author = os.getenv("CI_COMMIT_AUTHOR", "")

            summary = f"[자동화 버그] {test_name} 테스트 실패"
            description = (
                f"UI 자동화 테스트 실행 중 결함이 발견되었습니다.\n\n"
                f"* 🌐 실행 환경:* Chrome / Base URL: {item.funcargs.get('base_url', BASE_UI_URL)}\n"
                f"* 👤 실행한 사람:* {triggered_by} ({triggered_email})\n"
                f"* ✏️ 커밋 작성자:* {commit_author}\n"
                f"* 📝 테스트 케이스:* {test_name}\n\n"
                f"*🚨 발생한 에러 메시지:*\n"
                f"{{code:python}}\n{clean_error_message}\n{{code}}\n\n" # Jira 코드블록 적용
                f"자세한 화면 캡처는 본 티켓의 *첨부파일*을 확인해 주세요."
                #f"📊 *Allure - 자세한 화면 캡처 및 로그 확인:* [{report_url}|{report_url}]"
            )

            #5. Jira 환경변수가 설정된 경우에만 티켓 생성, 중복 티켓 방지 로직 포함
            
            issue_key = None #초기값 설정

            if os.getenv("CI") and all([JIRA_URL, JIRA_EMAIL, JIRA_API_TOKEN, JIRA_PROJECT_KEY]):
                existing_jira_key = is_duplicate_jira_ticket(summary)
                if existing_jira_key:
                    # 기존 티켓에 재발생 댓글 추가
                    add_jira_comment(existing_jira_key,
                        f"🔄 *재발생 확인*\n"
                        f"* 👤 실행한 사람:* {triggered_by} ({triggered_email})\n"
                        f"* ✏️ 커밋 작성자:* {commit_author}\n\n"
                        f"*🚨 에러 메시지:*\n"
                        f"{{code:python}}\n{clean_error_message}\n{{code}}"
                    )
                    issue_key = existing_jira_key
                    logger.info(f"[JIRA 댓글] 기존 티켓에 재발생 기록: {existing_jira_key}")
                else:
                    # 새 티켓 생성
                    issue_key = create_jira_bug_ticket(summary, description)
            #CI/CD 환경일때만 지라 연동 - 로컬에서도 하고 싶으면 os.getenv("CI") and을 제거하면 됨 + env에 지라 환경변수 설정 필요

            #6. 티켓 생성이 성공했다면 스크린샷 첨부
            if issue_key:
                attach_image_to_jira(issue_key, screenshot_bytes)
            else:
                logger.info("[JIRA 스킵] 환경변수 미설정 - 로컬 실행으로 간주하여 티켓을 생성하지 않습니다.")

            #7. GitLab 이슈 생성
            if os.getenv("CI") and os.getenv("GITLAB_ISSUE_TOKEN"):
                gitlab_description = description.replace(
                    "자세한 화면 캡처는 본 티켓의 *첨부파일*을 확인해 주세요.",
                    f"📎 스크린샷은 Jira 티켓을 확인해 주세요: {JIRA_URL}/browse/{issue_key}" if issue_key else ""
                )
                existing_gitlab_id = get_duplicate_gitlab_issue_id(summary)
                if existing_gitlab_id:
                    # 기존 이슈에 재발생 댓글 추가
                    add_gitlab_comment(existing_gitlab_id,
                        f"🔄 **재발생 확인**\n"
                        f"- 👤 실행한 사람: {triggered_by} ({triggered_email})\n"
                        f"- ✏️ 커밋 작성자: {commit_author}\n\n"
                        f"```\n{clean_error_message}\n```"
                    )
                else:
                    # 새 이슈 생성
                    create_gitlab_issue(summary, gitlab_description)

            
@pytest.fixture
def behavior_page(logged_in_driver, base_url):
    """행동특성 페이지 진입까지 완료된 페이지 객체를 반환합니다."""
    page = ToolBehaviorPage(logged_in_driver, base_url)
    page.navigate_to_tool_behavior_page()
    return page
>>>>>>> 6fa1b50d4f7ed5d9971d5a2308f50695132232e5
