"""
Parser Agent - извлечение структурированных данных из распознанного текста
"""

import logging

logger = logging.getLogger(__name__)

# TODO: Реализовать ParserAgent с использованием Claude API
# См. docs/DEVELOPMENT_PLAN.md для деталей

class ParserAgent:
    """Агент для парсинга OCR-текста в структурированные данные"""

    def __init__(self):
        logger.info("Инициализирую ParserAgent...")
        # TODO: Инициализировать Anthropic client

    def parse_text(self, ocr_text: str):
        """Извлечь структурированные данные из распознанного текста"""
        raise NotImplementedError("ParserAgent.parse_text() еще не реализован")
