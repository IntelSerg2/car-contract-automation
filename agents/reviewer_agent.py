"""
Reviewer Agent - ручной ревью и редактирование данных перед заполнением договора.

Чистая логика ревью, не зависящая от UI: подготовка данных к показу, применение
правок по точечным путям, повторная валидация и отклонение. Streamlit UI
(ui/streamlit_app.py) использует этот агент как backend.
"""

import copy
import logging

from models.contract_data import ValidationResult

logger = logging.getLogger(__name__)


class ReviewerAgent:
    """Агент для ручного ревью и подтверждения данных перед заполнением договора."""

    def __init__(self, validator=None):
        if validator is None:
            from agents.validator_agent import ValidatorAgent

            validator = ValidatorAgent()
        self.validator = validator
        logger.info("Инициализирую ReviewerAgent...")

    def request_review(self, data: dict, validation_result: ValidationResult = None) -> dict:
        """Подготовить данные для ручного ревью в UI.

        Возвращает словарь с самими данными, списком ошибок валидации и
        перечнем редактируемых полей (точечные пути ко всем листовым полям).
        """
        logger.info("Готовлю данные к ручному ревью")
        errors = list(validation_result.errors) if validation_result else []
        warnings = list(validation_result.warnings) if validation_result else []
        return {
            "data": data,
            "errors": errors,
            "warnings": warnings,
            "editable_fields": self._leaf_paths(data),
        }

    def apply_edits(self, data: dict, edits: dict) -> dict:
        """Применить правки по точечным путям, вернуть новую копию данных.

        edits — плоский словарь вида {"price": 1600000, "seller.name": "..."}.
        Исходный словарь не мутируется.
        """
        logger.info("Применяю правки ревьюера: %d поле(й)", len(edits))
        updated = copy.deepcopy(data)
        for dotted_key, value in edits.items():
            self._set_by_path(updated, dotted_key, value)
        return updated

    def confirm(self, data: dict) -> ValidationResult:
        """Заново провалидировать данные после правок."""
        logger.info("Повторная валидация после ревью")
        return self.validator.validate(data)

    @staticmethod
    def reject(data: dict, reason: str = "") -> dict:
        """Отклонить документ с указанием причины."""
        logger.info("Документ отклонён ревьюером: %s", reason)
        return {"approved": False, "reason": reason, "data": data}

    # ----- Вспомогательные методы -----

    @classmethod
    def _leaf_paths(cls, data: dict, prefix: str = "") -> list:
        """Собрать точечные пути ко всем листовым (не-словарным) полям."""
        paths = []
        for key, value in data.items():
            full_key = f"{prefix}.{key}" if prefix else key
            if isinstance(value, dict):
                paths.extend(cls._leaf_paths(value, full_key))
            else:
                paths.append(full_key)
        return paths

    @staticmethod
    def _set_by_path(data: dict, dotted_key: str, value) -> None:
        """Записать значение во вложенный словарь по точечному пути."""
        parts = dotted_key.split(".")
        node = data
        for part in parts[:-1]:
            node = node.setdefault(part, {})
        node[parts[-1]] = value