"""
OCR Agent - распознавание текста из отсканированных документов через Claude Vision.

Изображение кодируется в base64 и передаётся image-блоком в Claude; модель
извлекает весь видимый текст. Anthropic-клиент инъектируется (для тестов
подменяется моком); по умолчанию создаётся из ANTHROPIC_API_KEY окружения.
"""

import base64
import logging
from datetime import datetime
from pathlib import Path

from models.contract_data import OCRResult

logger = logging.getLogger(__name__)

# Модель Claude по умолчанию (vision). Менять только при явной необходимости.
DEFAULT_MODEL = "claude-opus-4-8"

# MIME-типы по расширению файла.
_MEDIA_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".gif": "image/gif",
    ".webp": "image/webp",
}

_OCR_PROMPT = (
    "Извлеки весь текст с этого отсканированного документа. "
    "Сохрани структуру и порядок строк. Верни только распознанный текст, "
    "без пояснений и комментариев."
)


class OCRAgent:
    """Агент для распознавания текста (OCR) через Claude Vision."""

    def __init__(self, client=None, model: str = DEFAULT_MODEL, max_tokens: int = 4096):
        self.model = model
        self.max_tokens = max_tokens
        if client is None:
            import anthropic  # ленивый импорт: тесты работают без реального ключа

            client = anthropic.Anthropic()
        self.client = client
        logger.info("Инициализирую OCRAgent (модель: %s)", model)

    def recognize_text(self, image_path: str) -> OCRResult:
        """Распознать текст из изображения, вернуть OCRResult."""
        path = Path(image_path)
        if not path.exists():
            raise FileNotFoundError(f"Изображение не найдено: {image_path}")

        logger.info("Распознаю текст: %s", image_path)
        media_type = _MEDIA_TYPES.get(path.suffix.lower(), "image/png")
        encoded = base64.standard_b64encode(path.read_bytes()).decode("ascii")

        message = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": media_type,
                                "data": encoded,
                            },
                        },
                        {"type": "text", "text": _OCR_PROMPT},
                    ],
                }
            ],
        )

        raw_text = self._extract_text(message)
        confidence = 0.95 if raw_text.strip() else 0.0

        logger.info("✅ Распознано символов: %d", len(raw_text))
        return OCRResult(
            raw_text=raw_text,
            confidence=confidence,
            timestamp=datetime.now().isoformat(),
        )

    @staticmethod
    def _extract_text(message) -> str:
        """Собрать текст из текстовых блоков ответа Claude."""
        parts = []
        for block in getattr(message, "content", []) or []:
            text = getattr(block, "text", None)
            if isinstance(text, str):
                parts.append(text)
        return "\n".join(parts).strip()