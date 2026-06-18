"""
Тесты для OCRAgent. См. docs/DEVELOPMENT_PLAN.md (Фаза 2).
"""

import pytest

from agents.ocr_agent import OCRAgent


def test_ocr_agent_instantiates():
    """Агент создаётся без ошибок."""
    assert OCRAgent() is not None


@pytest.mark.skip(reason="OCRAgent.recognize_text() еще не реализован")
def test_recognize_text_returns_result():
    """TODO: распознавание возвращает OCRResult с confidence >= 0.85."""
    ...
