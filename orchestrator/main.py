"""
Главный оркестратор для координации всех агентов
"""

import logging
from enum import Enum
from datetime import datetime
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)


class ProcessingStatus(str, Enum):
    """Статусы обработки документа"""
    PENDING = "pending"
    OCR_IN_PROGRESS = "ocr_in_progress"
    PARSING_IN_PROGRESS = "parsing_in_progress"
    VALIDATION_IN_PROGRESS = "validation_in_progress"
    REVIEW_REQUIRED = "review_required"
    FILLING_IN_PROGRESS = "filling_in_progress"
    EXPORT_IN_PROGRESS = "export_in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class ProcessingResult:
    """Результат обработки документа"""
    
    def __init__(self, document_id: str):
        self.document_id = document_id
        self.status = ProcessingStatus.PENDING
        self.ocr_result = None
        self.parser_result = None
        self.validation_result = None
        self.contract_data = None
        self.export_results = None
        self.errors = []
        self.created_at = datetime.now()


class Orchestrator:
    """Главный оркестратор мультиагентной системы"""

    def __init__(self, ocr=None, parser=None, validator=None,
                 filler=None, exporter=None):
        """Инициализировать оркестратор с агентами.

        Агенты можно внедрить (для тестов); по умолчанию создаются реальные.
        """
        logger.info("🚀 Инициализирую Orchestrator...")

        from agents.ocr_agent import OCRAgent
        from agents.parser_agent import ParserAgent
        from agents.validator_agent import ValidatorAgent
        from agents.filler_agent import FillerAgent
        from agents.exporter_agent import ExporterAgent

        self.ocr = ocr or OCRAgent()
        self.parser = parser or ParserAgent()
        self.validator = validator or ValidatorAgent()
        self.filler = filler or FillerAgent()
        self.exporter = exporter or ExporterAgent()

        self.processing_queue = {}
        logger.info("✅ Orchestrator готов к работе")

    async def process_document(self,
                               image_path: str,
                               auto_approve: bool = False) -> ProcessingResult:
        """
        Обработать документ полностью: OCR -> Parser -> Validator ->
        (Filler -> Exporter, если данные валидны или auto_approve).

        Args:
            image_path: Путь к отсканированному документу
            auto_approve: Завершить обработку даже при ошибках валидации

        Returns:
            ProcessingResult с результатами обработки
        """
        document_id = self._generate_document_id()
        result = ProcessingResult(document_id)
        self.processing_queue[document_id] = result

        logger.info(f"🚀 Начинаю обработку документа: {document_id}")
        logger.info(f"   Файл: {image_path}")

        try:
            # 1. Распознавание текста
            result.status = ProcessingStatus.OCR_IN_PROGRESS
            result.ocr_result = self.ocr.recognize_text(image_path)

            # 2. Парсинг в структурированные данные
            result.status = ProcessingStatus.PARSING_IN_PROGRESS
            result.parser_result = self.parser.parse_text(result.ocr_result.raw_text)
            data = result.parser_result.extracted_data
            result.contract_data = data

            # 3. Валидация
            result.status = ProcessingStatus.VALIDATION_IN_PROGRESS
            result.validation_result = self.validator.validate(data)

            # 4. Развилка: ревью или продолжение
            if not result.validation_result.is_valid and not auto_approve:
                result.status = ProcessingStatus.REVIEW_REQUIRED
                result.errors = list(result.validation_result.errors)
                logger.info("⚠️ Документ %s требует ручного ревью", document_id)
                return result

            # 5. Заполнение шаблона
            result.status = ProcessingStatus.FILLING_IN_PROGRESS
            docx_path = self.filler.fill_template(data)

            # 6. Экспорт
            result.status = ProcessingStatus.EXPORT_IN_PROGRESS
            result.export_results = self.exporter.export(docx_path)

            result.status = ProcessingStatus.COMPLETED
            logger.info("✅ Документ %s обработан успешно", document_id)

        except Exception as exc:  # noqa: BLE001 — фиксируем сбой в результате
            result.status = ProcessingStatus.FAILED
            result.errors.append(str(exc))
            logger.error("❌ Ошибка обработки %s: %s", document_id, exc)

        return result
    
    @staticmethod
    def _generate_document_id() -> str:
        """Генерировать уникальный ID документа"""
        from uuid import uuid4
        return f"doc_{uuid4().hex[:8]}"
    
    @staticmethod
    def _generate_filename(contract_data: Dict[str, Any]) -> str:
        """Генерировать имя файла на основе данных договора"""
        try:
            seller_last_name = contract_data['seller']['name'].split()[0]
            buyer_last_name = contract_data['buyer']['name'].split()[0]
            vin = contract_data['car']['vin'][-4:]
            return f"contract_{seller_last_name}_{buyer_last_name}_{vin}".lower()
        except (KeyError, IndexError):
            return f"contract_{datetime.now().strftime('%Y%m%d_%H%M%S')}"


if __name__ == "__main__":
    import asyncio
    
    async def main():
        orchestrator = Orchestrator()
        # Пример использования
        # result = await orchestrator.process_document("sample.jpg")
        # print(f"Status: {result.status}")
    
    asyncio.run(main())
