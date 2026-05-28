import sys
import os
import pytest
import time

# 프로젝트 경로 설정
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)          
sys.path.append(os.path.dirname(current_dir))  

from pages.fa_page import FAPage 

@pytest.fixture
def fa_page(driver, base_url):
    """비밀번호 찾기(Find Account) 첫 화면까지 완전히 진입을 보장하는 피스처"""
    page = FAPage(driver)
    driver.get(base_url) 
    time.sleep(1.5)  # 메인 페이지 로딩 대기
    
    # 비밀번호 찾기 링크 클릭 후 페이지 전환 대기
    page.click_forgot_password()
    time.sleep(1.5)  
    return page


# --- [ 테스트 케이스 시작 ] ---

def test_fa_001_email_success(fa_page):
    """FA-001: 가입한 이메일로 가입하여 찾기 (정상 케이스)"""
    fa_page.open()
    fa_page.enter_email("test_user@elice.io")  
    time.sleep(0.5)
    fa_page.click_send_button()
    time.sleep(1.5)  # 인증번호 발송 후 화면 전환 대기
    
    fa_page.enter_verification_code("123456")  
    time.sleep(0.5)
    fa_page.enter_new_password("ElicePass123!")
    time.sleep(0.5)
    fa_page.click_reset_password_submit()

def test_fa_002_email_validation(fa_page):
    """FA-002: 이메일 유효성 검사"""
    fa_page.enter_email("invalid_email_format")  
    time.sleep(1)  # 에러 메시지 출력 대기
    
    # 💡 시스템 언어가 영어이므로 영문 메시지로 검증합니다.
    assert fa_page.get_error_message_text() == "Invalid email format."
    assert not fa_page.is_send_btn_enabled()

def test_fa_003_unregistered_email(fa_page):
    """FA-003: 가입하지 않은 이메일 입력"""
    fa_page.enter_email("not_found_user@elice.io")  
    time.sleep(1)
    
    # 💡 영문 에러 메시지 매칭 (실제 웹에 뜨는 문구로 매칭 필요)
    assert fa_page.get_error_message_text() == "This email is not registered."
    assert not fa_page.is_send_btn_enabled()

def test_fa_004_phone_success(fa_page):
    """FA-004: 휴대폰 번호로 찾기(있는 번호)"""
    fa_page.switch_to_phone_finding()
    time.sleep(0.5)
    fa_page.enter_phone_number("01012345678")
    time.sleep(0.5)
    fa_page.click_send_button()
    time.sleep(1.5)  # 인증문자 발송 대기
    
    fa_page.enter_verification_code("654321")  
    time.sleep(0.5)
    fa_page.enter_new_password("ElicePhone123!")
    time.sleep(0.5)
    fa_page.click_reset_password_submit()

def test_fa_005_phone_timeout(fa_page):
    """FA-005: 휴대폰 번호로 찾기(인증 코드 만료)"""
    fa_page.switch_to_phone_finding()
    time.sleep(0.5)
    fa_page.enter_phone_number("01012345678")
    fa_page.click_send_button()
    time.sleep(2)  # 타임아웃 발생할 때까지 대기 상황 모사
    
    # 💡 시스템 영문 문구 반영
    assert fa_page.get_error_message_text() == "Verification code has expired. Please try again."

def test_fa_006_unregistered_phone(fa_page):
    """FA-006: 휴대폰 번호로 찾기(가입되지 않은 번호)"""
    fa_page.switch_to_phone_finding()
    time.sleep(0.5)
    fa_page.enter_phone_number("01099998888")  
    time.sleep(1)
    
    # 💡 시스템 영문 문구 반영
    assert fa_page.get_error_message_text() == "Unregistered phone number."

def test_fa_007_phone_validation(fa_page):
    """FA-007: 휴대폰 번호 유효성 검사"""
    fa_page.switch_to_phone_finding()
    time.sleep(0.5)
    fa_page.enter_phone_number("1234")  
    time.sleep(1)
    
    # ✅ 로그에서 확인된 명확한 영문 에러 메시지로 수정 완료!
    assert fa_page.get_error_message_text() == "Invalid number format."

def test_fa_008_already_has_valid_code(fa_page):
    """FA-008: 이미 인증 코드를 받으셨나요?(맞는 인증 코드)"""
    fa_page.click_already_have_code()
    time.sleep(1)
    
    fa_page.enter_verification_code("111222")  
    time.sleep(0.5)
    fa_page.enter_new_password("EliceReset123!")
    time.sleep(0.5)
    fa_page.click_reset_password_submit()

def test_fa_009_already_has_invalid_code(fa_page):
    """FA-009: 이미 인증 코드를 받으셨나요?(틀린 인증 코드)"""
    fa_page.click_already_have_code()
    time.sleep(1)
    
    fa_page.enter_verification_code("000000")  
    time.sleep(1)
    
    # 💡 시스템 영문 문구 반영
    expected_msg = "Invalid verification code. Please check again."
    assert fa_page.get_error_message_text() == expected_msg

def test_fa_010_go_back_to_login(fa_page):
    """FA-010: 로그인 페이지로 가기"""
    fa_page.click_go_to_login()
    time.sleep(1.5) 
    
    assert "/accounts/signin" in fa_page.driver.current_url