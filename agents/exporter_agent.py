"""
Exporter Agent - экспорт заполненного договора в DOCX и PDF
"""

import logging

logger = logging.getLogger(__name__)

# TODO: Реализовать ExporterAgent (DOCX -> PDF)
# См. docs/DEVELOPMENT_PLAN.md

class ExporterAgent:
    """Агент для экспорта готового договора в форматы DOCX и PDF"""

    def __init__(self):
        logger.info("Инициализирую ExporterAgent...")

    def export(self, docx_path: str):
        """Экспортировать договор в DOCX и PDF, вернуть пути к файлам"""
        raise NotImplementedError("ExporterAgent.export() еще не реализован")
