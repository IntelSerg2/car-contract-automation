"""
Validator Agent - валидация извлеченных данных по бизнес-правилам.

Сначала данные проверяются Pydantic-моделью ContractData (формат VIN, серия/
номер паспорта, диапазоны дат), затем применяются кросс-полевые бизнес-правила
из config/validators.py (цена, год, стороны сделки, согласованность дат).
"""

import logging

from pydantic import ValidationError

from models.contract_data import ContractData, ValidationResult
from config.validators import (
    validate_price,
    validate_year,
    validate_parties,
    validate_dates,
)

logger = logging.getLogger(__name__)


class ValidatorAgent:
    """Агент для валидации данных договора (VIN, паспорт, цена, даты)."""

    def __init__(self):
        logger.info("Инициализирую ValidatorAgent...")

    def validate(self, data: dict) -> ValidationResult:
        """Проверить данные на корректность и консистентность.

        Возвращает ValidationResult с собранными ошибками. Договор считается
        требующим ручного ревью, если есть хотя бы одна ошибка.
        """
        logger.info("Начинаю валидацию данных договора")

        # Шаг 1: проверка формата через Pydantic.
        try:
            contract = ContractData(**data)
        except ValidationError as exc:
            errors = [self._format_pydantic_error(e) for e in exc.errors()]
            logger.warning("Pydantic-валидация не пройдена: %d ошибок", len(errors))
            return ValidationResult(
                is_valid=False,
                errors=errors,
                warnings=[],
                requires_review=True,
            )

        # Шаг 2: бизнес-правила (данные уже формально корректны).
        errors: list[str] = []
        errors += validate_price(contract.price)
        errors += validate_year(contract.car.year)
        errors += validate_parties(contract.seller, contract.buyer)
        errors += validate_dates(
            contract.contract_date,
            contract.seller.issue_date,
            contract.buyer.issue_date,
        )

        is_valid = not errors
        if is_valid:
            logger.info("✅ Данные договора валидны")
        else:
            logger.warning("Найдено %d ошибок бизнес-правил", len(errors))

        return ValidationResult(
            is_valid=is_valid,
            errors=errors,
            warnings=[],
            requires_review=not is_valid,
        )

    @staticmethod
    def _format_pydantic_error(err: dict) -> str:
        """Привести ошибку Pydantic к читаемой строке с путём поля."""
        location = ".".join(str(part) for part in err.get("loc", ()))
        message = err.get("msg", "некорректное значение")
        return f"{location}: {message}" if location else message