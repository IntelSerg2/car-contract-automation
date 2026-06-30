"""
Тесты для ValidatorAgent и правил валидации.
"""

from agents.validator_agent import ValidatorAgent
from config.validators import validate_price, validate_year, validate_parties
from models.contract_data import PassportData, ValidationResult


# ----- Юнит-тесты отдельных правил -----

def test_valid_price_passes():
    """Цена в допустимом диапазоне не даёт ошибок."""
    assert validate_price(1_500_000) == []


def test_too_low_price_fails():
    """Слишком низкая цена даёт ошибку."""
    assert validate_price(1) != []


def test_too_high_price_fails():
    """Слишком высокая цена даёт ошибку."""
    assert validate_price(999_999_999) != []


def test_valid_year_passes():
    """Год выпуска в допустимом диапазоне не даёт ошибок."""
    assert validate_year(2015) == []


def test_year_out_of_range_fails():
    """Год выпуска вне диапазона даёт ошибку."""
    assert validate_year(1800) != []


def test_different_parties_pass():
    """Разные продавец и покупатель — без ошибок."""
    seller = PassportData(name="Иванов И.И.", passport_series="1234",
                          passport_number="567890", issued_by="МВД",
                          issue_date="2015-03-20")
    buyer = PassportData(name="Петров П.П.", passport_series="5678",
                         passport_number="901234", issued_by="МВД",
                         issue_date="2014-06-15")
    assert validate_parties(seller, buyer) == []


def test_same_parties_fail():
    """Совпадающие паспорта продавца и покупателя — ошибка."""
    p = PassportData(name="Иванов И.И.", passport_series="1234",
                     passport_number="567890", issued_by="МВД",
                     issue_date="2015-03-20")
    assert validate_parties(p, p.model_copy()) != []


# ----- Тесты ValidatorAgent (чёрный ящик) -----

def test_valid_data_passes(valid_contract_dict):
    """Корректные данные проходят валидацию."""
    res = ValidatorAgent().validate(valid_contract_dict)
    assert isinstance(res, ValidationResult)
    assert res.is_valid
    assert res.errors == []
    assert res.requires_review is False


def test_price_below_min_fails(valid_contract_dict):
    """Цена ниже минимума делает договор невалидным."""
    valid_contract_dict["price"] = 1000
    res = ValidatorAgent().validate(valid_contract_dict)
    assert not res.is_valid
    assert any("Цена" in e for e in res.errors)
    assert res.requires_review is True


def test_same_seller_buyer_fails(valid_contract_dict):
    """Продавец и покупатель — одно лицо: невалидно."""
    valid_contract_dict["buyer"] = dict(valid_contract_dict["seller"])
    res = ValidatorAgent().validate(valid_contract_dict)
    assert not res.is_valid
    assert any("продав" in e.lower() or "покупател" in e.lower() for e in res.errors)


def test_invalid_vin_fails(valid_contract_dict):
    """Некорректный VIN (схвачен Pydantic) делает данные невалидными."""
    valid_contract_dict["car"]["vin"] = "SHORTVIN"
    res = ValidatorAgent().validate(valid_contract_dict)
    assert not res.is_valid
    assert res.errors