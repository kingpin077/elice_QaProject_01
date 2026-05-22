"""
PPT 생성 기능에 대한 UI 시나리오 테스트 스크립트.
"""

import pytest
import allure
import logging
from pages.tool_page import ToolPage
from pages.tool_ppt_page import ToolPptPage

logger = logging.getLogger(__name__)

@allure.feature("도구 기능")
@allure.story("PPT 생성")
class TestPpt:
    """PPT 생성 기능 검증 테스트 스위트"""

    @allure.title("[TP-001] ppt 생성 테스트")