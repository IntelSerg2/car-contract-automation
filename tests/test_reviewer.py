"""
Тесты для ReviewerAgent — подготовка данных к ручному ревью и применение правок.

Логика ревью отделена от Streamlit UI, поэтому тестируется без UI-фреймворка.
"""

from agents.reviewer_agent import ReviewerAgent
from models.contract_data import ValidationResult


def test_request_review_returns_data_and_errors(valid_contract_dict):
    """request_review отдаёт данные, ошибки и список редактируемых полей."""
    validation = ValidationResult(
        is_valid=False, errors=["price: ошибка"], warnings=[], requires_review=True)
    review = ReviewerAgent().request_review(valid_contract_dict, validation)

    assert review["data"] == valid_contract_dict
    assert review["errors"] == ["price: ошибка"]
    assert "price" in review["editable_fields"]
    assert "seller.name" in review["editable_fields"]


def test_apply_edits_updates_nested_fields(valid_contract_dict):
    """apply_edits применяет правки по точечным путям, не мутируя оригинал."""
    edits = {"price": 1600000, "seller.name": "Сидоров Сидор Сидорович"}
    updated = ReviewerAgent().apply_edits(valid_contract_dict, edits)

    assert updated["price"] == 1600000
    assert updated["seller"]["name"] == "Сидоров Сидор Сидорович"
    # оригинал не изменён
    assert valid_contract_dict["price"] == 1500000


def test_confirm_revalidates_after_fix(valid_contract_dict):
    """confirm заново валидирует данные через ValidatorAgent."""
    reviewer = ReviewerAgent()
    valid_contract_dict["price"] = 1000  # ниже минимума
    bad = reviewer.confirm(valid_contract_dict)
    assert not bad.is_valid

    fixed = reviewer.apply_edits(valid_contract_dict, {"price": 1500000})
    good = reviewer.confirm(fixed)
    assert good.is_valid


def test_reject_marks_data_rejected(valid_contract_dict):
    """reject возвращает признак отклонения и причину."""
    result = ReviewerAgent().reject(valid_contract_dict, reason="плохое качество скана")
    assert result["approved"] is False
    assert "плохое качество" in result["reason"]