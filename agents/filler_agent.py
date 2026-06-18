"""
Filler Agent - заполнение DOCX-шаблона договора данными
"""

import logging

logger = logging.getLogger(__name__)

# TODO: Реализовать FillerAgent (подстановка полей в templates/contract_template.docx)
# См. templates/README.md и docs/DEVELOPMENT_PLAN.md

class FillerAgent:
    """Агент для заполнения шаблона договора структурированными данными"""

    def __init__(self):
        logger.info("Инициализирую FillerAgent...")
        # TODO: Загрузить путь к шаблону из config.settings.TEMPLATE_PATH

    def fill_template(self, data: dict):
        """Заполнить DOCX-шаблон данными договора, вернуть путь к файлу"""
        raise NotImplementedError("FillerAgent.fill_template() еще не реализован")
