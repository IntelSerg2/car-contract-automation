"""
Тесты для ParserAgent. См. docs/DEVELOPMENT_PLAN.md (Фаза 2).
"""

import pytest

from agents.parser_agent import ParserAgent


def test_parser_agent_instantiates():
    """Агент создаётся без ошибок."""
    assert ParserAgent() is not None


@pytest.mark.skip(reason="ParserAgent.parse_text() еще не реализован")
def test_parse_text_extracts_fields():
    """TODO: парсинг возвращает ParserResult с confidence_score >= 0.90."""
    ...
