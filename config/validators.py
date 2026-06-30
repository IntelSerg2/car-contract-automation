"""
Правила валидации данных договора.

Базовые проверки формата (длина VIN, серия/номер паспорта, диапазон дат) уже
реализованы как field_validator в models/contract_data.py. Здесь собираются
дополнительные бизнес-правила и кросс-полевые проверки, которые использует
ValidatorAgent (config.settings.VALIDATION_RULES задаёт пороги цены/года).
"""

import logging
from datetime import date

from config.settings import VALIDATION_RULES

logger = logging.getLogger(__name__)


def validate_price(price: int) -> list[str]:
    """Проверить цену по диапазону из VALIDATION_RULES. Вернуть список ошибок."""
    errors: list[str] = []
    if price < VALIDATION_RULES["min_price"]:
        errors.append(
            f"Цена {price} ниже минимально допустимой ({VALIDATION_RULES['min_price']})"
        )
    if price > VALIDATION_RULES["max_price"]:
        errors.append(
            f"Цена {price} выше максимально допустимой ({VALIDATION_RULES['max_price']})"
        )
    return errors


def validate_year(year: int) -> list[str]:
    """Проверить год выпуска авто по диапазону из VALIDATION_RULES."""
    errors: list[str] = []
    if year < VALIDATION_RULES["min_car_year"]:
        errors.append(
            f"Год выпуска {year} раньше минимально допустимого "
            f"({VALIDATION_RULES['min_car_year']})"
        )
    if year > VALIDATION_RULES["max_car_year"]:
        errors.append(
            f"Год выпуска {year} позже максимально допустимого "
            f"({VALIDATION_RULES['max_car_year']})"
        )
    return errors


def validate_parties(seller, buyer) -> list[str]:
    """Продавец и покупатель должны быть разными лицами.

    Аргументы — PassportData (или объекты с полями passport_series/
    passport_number). Сравнение идёт по серии и номеру паспорта.
    """
    errors: list[str] = []
    same_passport = (
        seller.passport_series == buyer.passport_series
        and seller.passport_number == buyer.passport_number
    )
    if same_passport:
        errors.append(
            "Продавец и покупатель не могут быть одним лицом "
            "(совпадают серия и номер паспорта)"
        )
    return errors


def validate_dates(contract_date: date, seller_issue: date, buyer_issue: date) -> list[str]:
    """Дата договора не должна быть раньше дат выдачи паспортов сторон."""
    errors: list[str] = []
    if contract_date < seller_issue:
        errors.append(
            "Дата договора раньше даты выдачи паспорта продавца"
        )
    if contract_date < buyer_issue:
        errors.append(
            "Дата договора раньше даты выдачи паспорта покупателя"
        )
    return errors
