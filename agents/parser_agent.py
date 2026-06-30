"""
Parser Agent - извлечение структурированных данных из распознанного текста.

Текст OCR передаётся Claude с инструкцией вернуть JSON по схеме ContractData.
Ответ парсится и валидируется Pydantic-моделью: успех -> высокая уверенность и
пустой список ошибок; проблемы формата/полей -> ошибки и пониженная уверенность.
"""

import json
import logging
import re

from pydantic import ValidationError

from models.contract_data import ContractData, ParserResult

logger = logging.getLogger(__name__)

DEFAULT_MODEL = "claude-opus-4-8"

_PARSE_PROMPT = (
    "Ниже распознанный текст документов для договора купли-продажи автомобиля. "
    "Извлеки данные и верни СТРОГО JSON-объект со следующими полями: "
    "seller{{name, passport_series, passport_number, issued_by, issue_date}}, "
    "buyer{{...то же...}}, "
    "car{{brand, model, vin, state_number, year, color}}, "
    "price (целое, рубли), currency, contract_date (ГГГГ-ММ-ДД), payment_method. "
    "Даты в формате ГГГГ-ММ-ДД. Без пояснений, только JSON.\n\nТекст:\n{text}"
)

# JSON, возможно обёрнутый в ```json ... ``` или ``` ... ```.
_FENCE_RE = re.compile(r"```(?:json)?\s*(.*?)\s*```", re.DOTALL)


class ParserAgent:
    """Агент для парсинга OCR-текста в структурированные данные."""

    def __init__(self, client=None, model: str = DEFAULT_MODEL, max_tokens: int = 2048):
        self.model = model
        self.max_tokens = max_tokens
        if client is None:
            import anthropic  # ленивый импорт: тесты работают без реального ключа

            client = anthropic.Anthropic()
        self.client = client
        logger.info("Инициализирую ParserAgent (модель: %s)", model)

    def parse_text(self, ocr_text: str) -> ParserResult:
        """Извлечь структурированные данные из распознанного текста."""
        logger.info("Парсю текст в структурированные данные (%d симв.)", len(ocr_text))

        message = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            messages=[{"role": "user", "content": _PARSE_PROMPT.format(text=ocr_text)}],
        )
        response_text = self._extract_text(message)

        # Шаг 1: распарсить JSON.
        try:
            data = json.loads(self._strip_fences(response_text))
            if not isinstance(data, dict):
                raise ValueError("ожидался JSON-объект")
        except (json.JSONDecodeError, ValueError) as exc:
            logger.warning("Не удалось распарсить JSON: %s", exc)
            return ParserResult(
                extracted_data={},
                confidence_score=0.0,
                errors=[f"Не удалось распарсить ответ модели как JSON: {exc}"],
            )

        # Шаг 2: проверить полноту/формат через ContractData.
        try:
            ContractData(**data)
        except ValidationError as exc:
            errors = [self._format_error(e) for e in exc.errors()]
            logger.warning("Данные неполны/некорректны: %d ошибок", len(errors))
            return ParserResult(
                extracted_data=data,
                confidence_score=0.5,
                errors=errors,
            )

        logger.info("✅ Данные успешно извлечены и провалидированы")
        return ParserResult(extracted_data=data, confidence_score=0.95, errors=[])

    # ----- Вспомогательные методы -----

    @staticmethod
    def _strip_fences(text: str) -> str:
        """Извлечь содержимое из markdown-ограждения ```...```, если оно есть."""
        match = _FENCE_RE.search(text)
        return match.group(1) if match else text.strip()

    @staticmethod
    def _extract_text(message) -> str:
        """Собрать текст из текстовых блоков ответа Claude."""
        parts = []
        for block in getattr(message, "content", []) or []:
            value = getattr(block, "text", None)
            if isinstance(value, str):
                parts.append(value)
        return "\n".join(parts).strip()

    @staticmethod
    def _format_error(err: dict) -> str:
        location = ".".join(str(part) for part in err.get("loc", ()))
        message = err.get("msg", "некорректное значение")
        return f"{location}: {message}" if location else message