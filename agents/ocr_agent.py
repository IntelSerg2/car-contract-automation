"""
OCR Agent - распознавание текста из отсканированных документов
"""

import logging

logger = logging.getLogger(__name__)

# TODO: Реализовать OCRAgent с использованием Claude Vision API
# См. docs/DEVELOPMENT_PLAN.md для деталей

class OCRAgent:
    """Агент для распознавания текста (OCR)"""
    
    def __init__(self):
        logger.info("Инициализирую OCRAgent...")
        # TODO: Инициализировать Anthropic client
    
    def recognize_text(self, image_path: str):
        """Распознать текст из изображения"""
        raise NotImplementedError("OCRAgent.recognize_text() еще не реализован")
