"""
Тесты для ParserAgent — извлечение структурированных данных из текста.

Anthropic-клиент подменяется моком: реальные сетевые вызовы не выполняются.
"""

import json
from unittest.mock import MagicMock

from agents.parser_agent import ParserAgent
from models.contract_data import ParserResult

_VALID_JSON = json.dumps({
    "seller": {"name": "Иванов Иван Иванович", "passport_series": "1234",
               "passport_number": "567890", "issued_by": "МВД РФ",
               "issue_date": "2015-03-20"},
    "buyer": {"name": "Петров Петр Петрович", "passport_series": "5678",
              "passport_number": "901234", "issued_by": "МВД РФ",
              "issue_date": "2014-06-15"},
    "car": {"brand": "Toyota", "model": "Camry", "vin": "JT2BF18K0M0000001",
            "state_number": "А123БВ77", "year": 2015, "color": "Чёрный"},
    "price": 1500000, "currency": "RUB", "contract_date": "2024-01-15",
    "payment_method": "наличные",
}, ensure_ascii=False)


def _fake_client(text: str) -> MagicMock:
    block = MagicMock()
    block.text = text
    client = MagicMock()
    client.messages.create.return_value = MagicMock(content=[block])
    return client


def test_parser_agent_instantiates():
    """Агент создаётся с инъекцией мок-клиента."""
    assert ParserAgent(client=MagicMock()) is not None


def test_parse_returns_parserresult():
    """Корректный JSON от Claude -> ParserResult с данными и без ошибок."""
    res = ParserAgent(client=_fake_client(_VALID_JSON)).parse_text("любой текст")
    assert isinstance(res, ParserResult)
    assert res.extracted_data["price"] == 1500000
    assert res.confidence_score >= 0.9
    assert res.errors == []


def test_parse_handles_code_fences():
    """JSON в ```json ...``` тоже корректно парсится."""
    fenced = f"```json\n{_VALID_JSON}\n```"
    res = ParserAgent(client=_fake_client(fenced)).parse_text("текст")
    assert res.extracted_data["price"] == 1500000
    assert res.errors == []


def test_parse_invalid_json_reports_error():
    """Ответ без валидного JSON -> ошибки и низкая уверенность."""
    res = ParserAgent(client=_fake_client("это не документ")).parse_text("текст")
    assert res.errors
    assert res.confidence_score == 0.0


def test_parse_incomplete_data_reports_error():
    """Валидный JSON, но неполные данные -> ошибки валидации."""
    partial = json.dumps({"price": 1500000}, ensure_ascii=False)
    res = ParserAgent(client=_fake_client(partial)).parse_text("текст")
    assert res.errors
    assert res.confidence_score < 0.9