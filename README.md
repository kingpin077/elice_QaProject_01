# Helpy Chat UI 자동화 테스트 프로젝트

Elice Helpy Chat (`https://qaproject.elice.io`) 서비스의 UI 기능을 Selenium + Pytest 기반으로 검증하는 자동화 테스트 프로젝트입니다.
테스트 결과는 Allure 리포트로 시각화하며, 실패 시 Jira 티켓 자동 생성까지 연동됩니다.

---

## 프로젝트 구조

```
TP2-TI/
├── conftest.py                    # Pytest Fixture 전역 설정 (WebDriver, 로그인, Jira 연동)
├── requirements.txt               # 의존성 패키지 목록
├── account.json                   # 테스트 계정 정보 (Git에 포함하지 않음)
├── .env                           # 환경 변수 (Jira 연동 등)
│
├── pages/                         # Page Object Model (POM) 클래스
│   ├── base_page.py               # 모든 페이지의 부모 클래스 (공통 액션 래핑)
│   ├── login_page.py              # 로그인 페이지
│   ├── signup_page.py             # 회원가입 / 온보딩 페이지
│   ├── main_page.py               # 메인 채팅 페이지
│   ├── chat_page.py               # 채팅 기능 페이지
│   ├── tool_page.py               # 도구 목록 페이지
│   ├── tool_quiz_page.py          # 퀴즈 생성 도구 페이지
│   ├── tool_behavior_page.py      # 행동특성 도구 페이지
│   ├── tool_deepdive_page.py      # 심층분석 도구 페이지
│   ├── tool_detail_page.py        # 도구 상세 페이지
│   ├── tool_ppt_page.py           # PPT 생성 도구 페이지
│   ├── search_agent_page.py       # 에이전트 탐색 페이지
│   ├── search_agent_builder_page.py # 에이전트 만들기 페이지
│   ├── search_agent_my_page.py    # 내 에이전트 페이지
│   ├── ad_page.py                 # 광고/공지 페이지
│   ├── li_page.py                 # 로그인 페이지 (LI)
│   ├── si_page.py                 # 회원가입 페이지 (SI)
│   └── ts_page.py                 # 도구-수업지도안 페이지 (TS)
│
├── tests/ui/                      # 테스트 스크립트
│   ├── test_login.py              # 로그인 / 온보딩 (TC-LOGIN)
│   ├── test_main.py               # 메인 화면
│   ├── test_chat.py               # 채팅 기능
│   ├── test_tool_quiz.py          # 퀴즈 생성 도구
│   ├── test_tool_behavior.py      # 행동특성 도구
│   ├── test_tool_deepdive.py      # 심층분석 도구
│   ├── test_tool_detail.py        # 도구 상세
│   ├── test_tool_ppt.py           # PPT 생성 도구
│   ├── test_tool_search_agent.py  # 에이전트 탐색 
│   ├── test_li.py                 # 로그인 (LI)
│   ├── test_si.py                 # 회원가입 (SI)
│   ├── test_ts.py                 # 도구-수업지도안 (TS)
│   └── cleanup_my_agents.py       # 내 에이전트 정리 유틸리티
│
├── screenshots/                   # 테스트 중 캡처된 스크린샷
└── allure-results/                # Allure 리포트 원시 데이터
```

---

## 환경 설정

### 1. 의존성 설치

```bash
pip install -r requirements.txt
```

### 2. 계정 파일 생성

프로젝트 루트에 `account.json` 파일을 생성합니다.

```json
{
  "valid_id": "테스트 계정 이메일",
  "valid_password": "테스트 계정 비밀번호",
  "valid_name": "회원가입 테스트용 이름",
  "unregistered_id": "미가입 이메일",
  "signup_test_id": "회원가입/탈퇴 전용 이메일",
  "lock_test_id": "로그인 잠금 테스트용 이메일",
  "lock_test_password": "로그인 잠금 테스트용 비밀번호",
  "test_id": "이메일 형식 검사용 값"
}
```

### 3. 환경 변수 설정 (Jira 연동, 선택 사항)

`.env` 파일 또는 시스템 환경 변수에 아래 값을 설정합니다. 미설정 시 Jira 연동 없이 테스트는 정상 실행됩니다.

```
JIRA_BASE_URL=https://your-domain.atlassian.net
JIRA_EMAIL=your-email@example.com
JIRA_API_TOKEN=your-api-token
JIRA_PROJECT_KEY=YOUR_PROJECT_KEY
```

---

## 테스트 실행

### 전체 실행

```bash
pytest tests/ui/
```

### 특정 파일 실행

```bash
pytest tests/ui/test_tool_quiz.py
```

### Smoke 테스트만 실행

```bash
pytest -m smoke tests/ui/
```

### Smoke 테스트 제외 실행

```bash
pytest -m "not smoke" tests/ui/
```

### Allure 리포트 생성 및 열기

```bash
allure serve allure-results
```

---

## CI/CD 파이프라인

`.gitlab-ci.yml` 설정을 통해 머지 리퀘스트 생성/업데이트 또는 `develop`·`main` 브랜치에 머지 시 자동으로 테스트가 실행됩니다.

### 실행 조건

| 이벤트 | 실행 대상 |
|---|---|
| 머지 리퀘스트 생성 / 푸쉬 업데이트 | `smoke and not slow` 마커 테스트만 실행 |
| `develop` / `main` 브랜치 머지 | 전체 테스트 실행 (현재는 임시로 smoke만 실행 — 전체 실행으로 전환하려면 `.gitlab-ci.yml` 내 주석 해제) |

### 리포트 보관

테스트 결과는 Allure 리포트 형식으로 GitLab Artifacts에 **7일간** 보관됩니다.

### GitLab 러너

> **주의:** 현재 GitLab 러너는 **김상진 PC**에서 동작합니다.
> 해당 PC가 꺼져 있으면 파이프라인이 `pending` 상태에서 멈추거나 실패합니다.
> 파이프라인이 비정상적으로 멈출 경우, 러너 PC 전원을 먼저 확인하세요.

---

## 자동 버그 티켓 생성

테스트 실패 시 **Jira**와 **GitLab Issues** 두 곳에 버그 티켓이 자동으로 등록됩니다.

- CI 환경에서만 동작하며, 로컬 실행 시에는 생성되지 않습니다.
- 티켓에는 스크린샷, 에러 메시지, 실행자 정보가 자동으로 포함됩니다.
- 동일한 버그가 재발한 경우, 새 티켓을 생성하는 대신 기존 티켓에 **댓글**로 재발 이력을 기록합니다.
- GitLab 이슈에는 연결된 Jira 티켓 링크가 포함됩니다.

---

## 주요 테스트 케이스

| 구분 | 파일 | 테스트 ID | 기능 |
|---|---|---|---|
| 인증 | `test_si.py` | SI-001 ~ SI-015 | 회원가입 (회원가입/탈퇴, 유효성 검사, 입력 제한) |
| 인증 | `test_li.py` | LI-001 ~ LI-011 | 로그인 (성공, 빈 필드, 이메일 형식, 잠금) |
| 인증 | `test_login.py` | TC-LOGIN-001 | 로그인 및 온보딩 통합 성공 |
| 채팅 | `test_main.py` | MN-001 ~ MN-008 | 메인 화면 |
| 채팅 | `test_chat.py` | CH-001 ~ CH-014 | 채팅 기능 (일반 응답, 문맥 유지, 이미지 생성, PPT, 검색) |
| 도구 | `test_tool_behavior.py` | TB-001 ~ TB-013 | 행동특성 (학교급 선택, 생성 플로우, 키워드 검증) |
| 도구 | `test_tool_deepdive.py` | TI-001 ~ TI-008 | 심층분석 (브레드크럼, 버튼 상태, 입력 제한, 생성 확인) |
| 도구 | `test_tool_detail.py` | TD-001 ~ TD-010 | 도구 상세 (학급 정보, 학생 추가, 학교급, 검색) |
| 도구 | `test_tool_ppt.py` | TP-001 ~ TP-007 | PPT 생성 (생성, 입력 제한, 중단) |
| 도구 | `test_tool_quiz.py` | TQ-001 ~ TQ-008 | 퀴즈 생성 (브레드크럼, 유형별 생성, 난이도, 버튼 상태) |
| 도구 | `test_ts.py` | TS-001 ~ TS-015 | 수업지도안 (생성, 학교급/학년/과목 연동, 파일 업로드, 다운로드) |
| 에이전트 | `test_tool_search_agent.py` | SA-001 ~ SA-019 | 에이전트 탐색 / 빌더 / 내 에이전트 관리 |

---

## 기술 스택

| 항목 | 내용 |
|---|---|
| 언어 | Python 3.x |
| 테스트 프레임워크 | pytest |
| 브라우저 자동화 | Selenium 4 (Selenium Manager 내장) |
| 리포팅 | Allure |
| 이슈 추적 연동 | Jira REST API |
| 패턴 | Page Object Model (POM) |
| 대상 서비스 | https://qaproject.elice.io |

---

## 주요 설계 원칙

- **Page Object Model**: 페이지별 UI 요소와 액션을 `pages/` 클래스로 분리하여 유지보수성을 높입니다.
- **명시적 대기**: `BasePage`의 `WebDriverWait`을 통해 암묵적 대기 대신 명시적 대기를 사용합니다.
- **Fixture 기반 사전 조건**: `logged_in_driver` fixture로 로그인 선행 조건을 각 테스트에서 분리합니다.
- **실패 자동화**: 테스트 실패 시 `conftest.py`의 hook이 Allure 스크린샷 첨부 및 Jira 버그 티켓을 자동 생성합니다.
- **Locator 규칙**: 모든 locator는 CSS Selector로 작성합니다.
