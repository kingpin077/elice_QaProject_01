import logging
import random
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
import time
from selenium.webdriver.support.expected_conditions import visibility_of_any_elements_located

logger = logging.getLogger(__name__)


class TestMain:
    @pytest.fixture(autouse=True)
    def setup(self, logged_in_driver):
        """ 로그인 """
        self.driver = logged_in_driver
        self.wait = WebDriverWait(self.driver, 10)

    @pytest.fixture
    def setup_chat(self):
        """ 대화 기록 남기기 """
        CHAT_INPUT = (By.CSS_SELECTOR, "textarea[name='input']")
        # 홈 아이콘 선택자
        HOME_AVATAR = (By.CSS_SELECTOR, "a[href='/ai-helpy-chat']")
        
        # 1.메시지 입력
        chat_input = self.wait.until(EC.element_to_be_clickable(CHAT_INPUT))
        chat_input.send_keys("테스트 메시지")
        chat_input.send_keys(Keys.ENTER)

        # 2. 전송 버튼 클릭
        # send_btn = self.wait.until(EC.element_to_be_clickable(SEND_BUTTON))
        # send_btn.click()
        time.sleep(2)

        home_btn = self.wait.until(EC.element_to_be_clickable(HOME_AVATAR))
        home_btn.click()
        time.sleep(1)
        yield

    def test_MN_001(self):
        """ 채팅 모델 변경 및 적용 테스트 """
        # 1. 현재 선택된 모델 확인 (클릭 전에 텍스트 읽기)
        svg = self.wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "svg[data-icon='chevron-down']"))
        )
        model_button = self.driver.execute_script("return arguments[0].closest('button')", svg)
        current_model = model_button.find_element(By.CSS_SELECTOR, "p").text

        # 2. 드롭다운 클릭
        model_button.click()

        # 모델별 설명 텍스트 (한국어 또는 영어 중 하나면 통과)
        MODEL_DESCRIPTIONS = {
            "Helpy Pro Agent": [
                "검색이나 앱 등 다양한 도구를 함께 활용하여 수업 계획, 프로젝트 관리, 학교·사무 업무 정리를 지원하는 업무 중심 AI 비서입니다.",
                "Task-oriented assistant that can also use tools (such as search or apps) to support lesson planning, project management, and organizing school or office work.",  # TODO: Helpy Pro Agent 영어 설명
            ],
            "Helpy Edu": [
                "학습 과정에서 새로운 개념을 단계적으로 안내하고, 퀴즈를 활용한 이해도 점검을 통해 과제 수행과 시험 준비, 자기주도 학습을 안정적으로 지원하는 교육 특화 AI 모델입니다.",
                "Education-focused model that excels at guided learning by providing step-by-step explanations and frequent quizzes to support effective study.",  # TODO: Helpy Edu 영어 설명
            ],
        }

        # 3. 드롭다운 항목 전체 저장
        items = self.wait.until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, "ul[role='menu'] li"))
        )

        # 4. 현재 선택값에 따라 반대 모델 클릭
        if current_model == "Helpy Pro Agent":
            target = "Helpy Edu"
        else:
            target = "Helpy Pro Agent"
        for item in items:
            if item.text == target:
                item.click()
                break

        # 5. 버튼 텍스트 변경 확인
        svg = self.wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "svg[data-icon='chevron-down']"))
        )
        model_button = self.driver.execute_script("return arguments[0].closest('button')", svg)
        new_model_text = model_button.find_element(By.CSS_SELECTOR, "p").text

        assert new_model_text == target, f"모델 전환 실패. 현재: {new_model_text}"


        # 6. 화면 중앙 설명 텍스트 변경 확인
        desc_element = self.wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, "div.MuiContainer-root p.MuiTypography-body1"))
        )
        actual_desc = desc_element.text.strip()
        allowed_descs = [t.strip() for t in MODEL_DESCRIPTIONS[target] if t.strip()]
        assert actual_desc in allowed_descs, (
            f"설명 텍스트 불일치 ({target}): {actual_desc}"
        )
        logger.info("AI 모델 변경 테스트 성공")


    # 1. 검증할 언어별 검증 텍스트 데이터 셋업
    @pytest.mark.parametrize("lang_name, expected_text", [
        ("English (United States)", {
            "sidebar": ["New Chat", "Search", "Tools", "Agent Explorer"],
            "profile_menu": ["Account Management", "Payment History", "Language Settings", "Customer Center", "Logout"] 
        }),
        ("한국어(대한민국)", {
            "sidebar": ["새 대화", "검색", "도구", "에이전트 탐색"],
            "profile_menu": ["계정 관리", "결제 내역", "언어 설정", "고객 센터", "로그아웃"]
        }),
        ("ไทย (ไทย)", {
            "sidebar": ["สร้างการสนทนาใหม่", "ค้นหา", "เครื่องมือ", "สำรวจเอเจนต์"], 
            "profile_menu": ["การจัดการบัญชี", "ประวัติการชำระเงิน", "การตั้งค่าภาษา", "ศูนย์บริการลูกค้า", "ออกจากระบบ"] 
        }),
        ("日本語 (日本)", {
            "sidebar": ["新しい会話", "検索", "ツール", "エージェントを探索"],
            "profile_menu": ["アカウント管理", "決済履歴", "言語設定", "カスタマーセンター", "ログアウト"] 
        })
    ],ids=["영어", "한국어", "태국어", "일본어"])
    def test_MN_002(self, lang_name, expected_text, request):
        """ 시스템 언어 변경 및 반영 테스트 """

        PROFILE_ICON = "button.MuiAvatar-root" # 우측 상단 프로필 버튼
        SIDEBAR_ITEMS = "ul.MuiList-root li.MuiListItem-root" # 왼쪽 사이드바 메뉴 4개의 공통 클래스
        PROFILE_MENU_ITEMS = "[data-elice-user-profile-content='true'] .MuiListItemButton-root" # 우상단 프로필 아이콘 내 메뉴들의 공통 클래스
        LANG_SETTING_MENU = "[data-menu-id='locale_setting']"

        # 1. 우측 상단 사용자 아이콘 클릭
        profile_btn = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, PROFILE_ICON)))
        profile_btn.click()
            
        # 2. '언어 설정' 메뉴를 클릭하여 서브 메뉴 열기
        lang_setting_menu = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, LANG_SETTING_MENU)))
        lang_setting_menu.click()
        time.sleep(0.5)

        # 3. 각 언어별 인덱스 매핑
        LANG_INDICES = {
            "English (United States)": 0,
            "한국어(대한민국)": 1,
            "ไทย (ไทย)": 2,
            "日本語 (日本)": 3
        }
        target_idx = LANG_INDICES[lang_name]

        # 4. 먼저 화면에 메뉴(div[role='presentation'])가 뜰 때까지 대기  
        from selenium.webdriver.support.expected_conditions import visibility_of_any_elements_located
        self.wait.until(visibility_of_any_elements_located((By.CSS_SELECTOR, "div[role='presentation']")))

        # 5. 모든 팝업 레이어 리스트업 (프로필 하단 메뉴, 언어 설정 메뉴)
        popovers = self.driver.find_elements(By.CSS_SELECTOR, "div[role='presentation']")

        # 6. 가장 마지막에 열린 메뉴
        current_sub_menu = popovers[-1]

        # 7. 마지막에 열린 메뉴에서 버튼 4개를 추출
        lang_options = current_sub_menu.find_elements(By.CSS_SELECTOR, ".MuiMenu-list [role='button']")

        # 8. 4개의 버튼 중 정확히 매핑된 언어별 인덱스 클릭
        lang_options[target_idx].click()

        time.sleep(1.5)  # 언어 변경 후 사이드바 텍스트 반영 대기

        # 9. 프로필·언어 메뉴마다 백드롭이 쌓임 → 한 번 클릭으로는 한 겹만 닫힘
        # for문 돌려서 백드롭들 제거
        body = self.driver.find_element(By.TAG_NAME, "body")
        for _ in range(5):
            backdrops = self.driver.find_elements(By.CSS_SELECTOR, "div.MuiBackdrop-root")
            if not backdrops:
                break
            self.driver.execute_script("arguments[0].click();", backdrops[-1])
            time.sleep(0.3)
        body.send_keys(Keys.ESCAPE)

        # 10. 왼쪽 사이드바 메뉴 4개 언어 검증
        sidebar_elements = self.driver.find_elements(By.CSS_SELECTOR, SIDEBAR_ITEMS) 
        for i, expected_sidebar_text in enumerate(expected_text["sidebar"]):
            actual_sidebar_text = sidebar_elements[i].text.strip()
            assert actual_sidebar_text == expected_sidebar_text, f"{lang_name} 사이드바 [{i}] 텍스트 불일치"


        # 11. 프로필 아이콘 클릭
        profile_btn = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, PROFILE_ICON)))
        self.driver.execute_script("arguments[0].click();", profile_btn)
        time.sleep(0.5)

        # 12. 프로필 메뉴 내부 언어별 텍스트 검증
        profile_menu_elements = self.driver.find_elements(By.CSS_SELECTOR, PROFILE_MENU_ITEMS)
        for j, expected_profile_text in enumerate(expected_text["profile_menu"]):
            actual_profile_text = profile_menu_elements[j].text.strip()
            assert actual_profile_text == expected_profile_text, f"{lang_name} 프로필 메뉴 [{j}] 텍스트 불일치"
                
        # 13. 프로필 메뉴 닫기
        self.driver.execute_script("arguments[0].click();", profile_btn)
        time.sleep(0.5)

        lang_label = request.node.callspec.id
        logger.info(f"{lang_label} 테스트 성공")

    def test_MN_003(self, test_user):
        """ 언어 변경 유지 테스트 (로그아웃·재로그인 후에도 언어 설정 유지) """
        # 우측 상단 프로필 아이콘
        PROFILE_ICON = "button.MuiAvatar-root" 
        # 우상단 프로필 아이콘 내 메뉴들의 공통 클래스
        PROFILE_MENU_ITEMS = "[data-elice-user-profile-content='true'] .MuiListItemButton-root"
        # 언어 설정 메뉴
        LANG_SETTING_MENU = "[data-menu-id='locale_setting']"
        # 로그인 페이지 비밀번호 입력 필드
        PASSWORD_INPUT = (By.CSS_SELECTOR, "input[name='password']")
        # 로그인 페이지 로그인 버튼
        LOGIN_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")

        # 현재 메뉴의 언어가 무엇인지 비교하기 위함
        LOCALE_PROFILE_MENUS = {
            "English (United States)": {
                "label": "영어",
                "menu": ["Account Management", "Payment History", "Language Settings", "Customer Center", "Logout"],
            },
            "한국어(대한민국)": {
                "label": "한국어",
                "menu": ["계정 관리", "결제 내역", "언어 설정", "고객 센터", "로그아웃"],
            },
            "ไทย (ไทย)": {
                "label": "태국어",
                "menu": ["การจัดการบัญชี", "ประวัติการชำระเงิน", "การตั้งค่าภาษา", "ศูนย์บริการลูกค้า", "ออกจากระบบ"],
            },
            "日本語 (日本)": {
                "label": "일본어",
                "menu": ["アカウント管理", "決済履歴", "言語設定", "カスタマーセンター", "ログアウト"],
            },
        }
        LANG_INDICES = {
            "English (United States)": 0,
            "한국어(대한민국)": 1,
            "ไทย (ไทย)": 2,
            "日本語 (日本)": 3,
        }

        # 1. 프로필 메뉴 열기
        profile_btn = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, PROFILE_ICON)))
        profile_btn.click()
        time.sleep(0.5)

        # 2. 현재 UI 언어 판별
        profile_menu_elements = self.driver.find_elements(By.CSS_SELECTOR, PROFILE_MENU_ITEMS)
        profile_texts = [el.text.strip() for el in profile_menu_elements]
        current_lang_name = None
        current_label = None

        # 프로필 메뉴 텍스트를 코드 상단의 셋업해둔 데이터와 비교하여 현재 언어 판별
        for lang_name, data in LOCALE_PROFILE_MENUS.items():
            if profile_texts == data["menu"]:
                current_lang_name = lang_name
                current_label = data["label"]
                break
        # 현재 언어를 판별하지 못했으면 에러 발생
        assert current_lang_name is not None, "프로필 메뉴로 현재 언어를 판별하지 못했습니다."

        # 3. 언어 설정 서브메뉴 열기
        lang_setting_menu = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, LANG_SETTING_MENU)))
        lang_setting_menu.click()
        time.sleep(0.5)
        self.wait.until(visibility_of_any_elements_located((By.CSS_SELECTOR, "div[role='presentation']")))
        popovers = self.driver.find_elements(By.CSS_SELECTOR, "div[role='presentation']")
        lang_options = popovers[-1].find_elements(By.CSS_SELECTOR, ".MuiMenu-list [role='button']")

        # 4. 현재 언어와 다른 언어를 무작위 선택 후 클릭
        other_lang_names = [n for n in LOCALE_PROFILE_MENUS if n != current_lang_name]
        target_lang_name = random.choice(other_lang_names)
        target_label = LOCALE_PROFILE_MENUS[target_lang_name]["label"]
        lang_options[LANG_INDICES[target_lang_name]].click()
        time.sleep(1.0)
        logger.info(f"언어 변경: {current_label} → {target_label}")

        # 5. 메뉴가 열린 상태에서 프로필 메뉴가 선택한 언어로 바뀌었는지 확인
        profile_menu_elements = self.driver.find_elements(By.CSS_SELECTOR, PROFILE_MENU_ITEMS)
        profile_texts = [el.text.strip() for el in profile_menu_elements]
        assert profile_texts == LOCALE_PROFILE_MENUS[target_lang_name]["menu"], (
            f"언어 변경 반영 실패: 기대 {target_lang_name}"
        )
        logger.info(f"언어 변경 확인: {target_label} UI 반영됨")

        # 6. 로그아웃 (여백 1번으로 언어 서브메뉴만 닫기, 프로필 메뉴는 유지)
        backdrops = self.driver.find_elements(By.CSS_SELECTOR, "div.MuiBackdrop-root")
        if backdrops:
            # 제일 마지막에 뜬 레이어 닫기
            backdrops[-1].click()  
            time.sleep(0.3)
        profile_menu_elements = self.driver.find_elements(By.CSS_SELECTOR, PROFILE_MENU_ITEMS)
        # 만약 프로필 메뉴까지 닫혔다면 사용자 프로필 다시 클릭
        if len(profile_menu_elements) < 5:
            profile_btn = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, PROFILE_ICON)))
            profile_btn.click()
            time.sleep(0.5)
            profile_menu_elements = self.driver.find_elements(By.CSS_SELECTOR, PROFILE_MENU_ITEMS)
        logout_btn = self.wait.until(EC.element_to_be_clickable(profile_menu_elements[-1]))
        logout_btn.click()

        # 7. 로그인 화면에서 비밀번호만 입력하고 로그인 버튼 클릭
        password_field = self.wait.until(EC.element_to_be_clickable(PASSWORD_INPUT))
        password_field.clear()
        password_field.send_keys(test_user["pw"])
        login_btn = self.wait.until(EC.element_to_be_clickable(LOGIN_BUTTON))
        login_btn.click()
        self.wait.until(EC.url_contains("ai-helpy-chat"))

        # 8. 재로그인 후 프로필 메뉴에서 언어가 로그아웃 직전과 같은지 확인
        profile_btn = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, PROFILE_ICON)))
        profile_btn.click()
        time.sleep(0.5)
        profile_menu_elements = self.driver.find_elements(By.CSS_SELECTOR, PROFILE_MENU_ITEMS)
        profile_texts = [el.text.strip() for el in profile_menu_elements]
        assert profile_texts == LOCALE_PROFILE_MENUS[target_lang_name]["menu"], (
            f"언어 설정 유지 실패: 기대 {target_lang_name}" 
        )

        logger.info(f"재로그인 후 언어 유지 확인: {target_label}")
        logger.info("언어 변경 유지 테스트 성공")

    def test_MN_004(self, setup_chat):
        """ 대화 제목 수정 테스트 """

        CHAT_TITLE = "테스트 메시지"
        NEW_CHAT_TITLE = "변경 테스트"
        CHAT_LIST = "ul[data-testid='virtuoso-item-list']"
        CHAT_ROW = f"{CHAT_LIST} a.MuiListItemButton-root"
        TITLE_IN_ROW = ".MuiListItemText-root p"

        # 1. 대화 목록에서 맨 위부터 "테스트 메시지" 제목인 첫번째 항목 찾기
        self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, CHAT_LIST)))
        target_row = None
        for row in self.driver.find_elements(By.CSS_SELECTOR, CHAT_ROW):
            title_el = row.find_element(By.CSS_SELECTOR, TITLE_IN_ROW)
            if title_el.text.strip() == CHAT_TITLE:
                target_row = row
                break
        assert target_row is not None, f"대화 목록에서 '{CHAT_TITLE}' 제목을 찾지 못했습니다."

        # "/ai-helpy-chat/chats/ed6ab8a0-d7a9-4266-ad3b-6bbef82fe498" 해당 채팅방으로 가는 링크 추출
        chat_href = target_row.get_attribute("href")

        # 2. 행에 마우스 올려 케밥 메뉴 버튼 표시
        ActionChains(self.driver).move_to_element(target_row).perform()
        time.sleep(0.3)
        kebab_btn = self.wait.until(
            lambda d: target_row.find_element(By.CSS_SELECTOR, ".menu-button button")
        )
        self.wait.until(EC.element_to_be_clickable(kebab_btn))
        kebab_btn.click()

        # 드롭다운 나올 때까지 기다리기
        menu_items = self.wait.until(
            EC.visibility_of_all_elements_located((By.CSS_SELECTOR, "ul[role='menu'] li"))
        )

        # 2개 이상의 드롭 다운 메뉴가 떴는지 검사 -> 클릭 이상 감지
        assert len(menu_items) >= 2, "케밥 메뉴 항목을 찾지 못했습니다"

        # 드롭다운 펼쳐지는 것 기다리기
        time.sleep(0.5)
    
        # 3. 나온 메뉴 중에 첫번째 span 클릭(수정하기 버튼)
        inner_clickable = menu_items[0].find_element(By.CSS_SELECTOR, "span")
        self.wait.until(EC.element_to_be_clickable(inner_clickable))
        inner_clickable.click()

        # 4. 수정하는 창에서 수정할 제목 입력
        RENAME_INPUT = (By.CSS_SELECTOR, "input[name='name']")
        rename_input = self.wait.until(EC.element_to_be_clickable(RENAME_INPUT))

        # 5.기존 제목 제거 (clear가 먹히지 않는 것을 확인 -> time.sleep을 남용할 수 없으니 키보드 단축키를 이용하여 대체)
        rename_input.click()
        rename_input.send_keys(Keys.CONTROL, "a")
        rename_input.send_keys(NEW_CHAT_TITLE)
        rename_input.send_keys(Keys.ENTER)

        # 6. 수정 팝업 닫힌 뒤 목록에 변경된 제목이 반영되었는지 확인
        self.wait.until(EC.invisibility_of_element_located(RENAME_INPUT))
        updated_title = None
        for row in self.driver.find_elements(By.CSS_SELECTOR, CHAT_ROW):
            if chat_href and row.get_attribute("href") != chat_href:
                continue
            title = row.find_element(By.CSS_SELECTOR, TITLE_IN_ROW).text.strip()
            # 일단 1차적으로 같은 링크를 들고 있는 행을 찾기
            if chat_href:
                updated_title = title
                break
            # 링크가 실시간으로 바뀌어 위 if에 안 걸렸을 때를 대비하여 방금 수정한 제목의 행이 있는지 확인
            if title == NEW_CHAT_TITLE:
                updated_title = title
                break
        # 읽은 대화 제목이 방금 수정에 사용한 "변경 테스트"이면 PASS
        assert updated_title == NEW_CHAT_TITLE, (
            f"제목 수정 실패: 기대 '{NEW_CHAT_TITLE}', 실제 '{updated_title}'"
        )
        logger.info(f"대화 제목 수정 확인: {CHAT_TITLE} → {NEW_CHAT_TITLE}")
        logger.info("대화 제목 수정 테스트 성공")
