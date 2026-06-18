"""
Правила валидации данных договора.

Базовые проверки формата (длина VIN, серия/номер паспорта, диапазон дат) уже
реализованы как field_validator в models/contract_data.py. Здесь собираются
дополнительные бизнес-правила и кросс-полевые проверки, которые использует
ValidatorAgent (config.settings.VALIDATION_RULES задаёт пороги цены/года).
"""

import logging
from config.settings import VALIDATION_RULES

logger = logging.getLogger(__name__)

# TODO: Реализовать бизнес-правила валидации.
# Примеры будущих проверок:
#   - цена в пределах VALIDATION_RULES['min_price'] .. ['max_price']
#   - год выпуска авто в пределах ['min_car_year'] .. ['max_car_year']
#   - контрольная сумма VIN
#   - продавец и покупатель — разные лица
#   - дата договора не раньше дат выдачи паспортов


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
