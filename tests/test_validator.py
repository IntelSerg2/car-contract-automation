"""
Тесты для ValidatorAgent и правил валидации.
"""

import pytest

from config.validators import validate_price


def test_valid_price_passes():
    """Цена в допустимом диапазоне не даёт ошибок."""
    assert validate_price(1_500_000) == []


def test_too_low_price_fails():
    """Слишком низкая цена даёт ошибку."""
    assert validate_price(1) != []


def test_too_high_price_fails():
    """Слишком высокая цена даёт ошибку."""
    assert validate_price(999_999_999) != []


@pytest.mark.skip(reason="ValidatorAgent.validate() еще не реализован")
def test_validator_agent_full_contract(sample_contract):
    """TODO: валидация корректного договора возвращает is_valid=True."""
    ...
