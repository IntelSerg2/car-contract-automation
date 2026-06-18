"""
Reviewer Agent - ручной ревью и редактирование данных через UI
"""

import logging

logger = logging.getLogger(__name__)

# TODO: Реализовать ReviewerAgent (логика ревью для Streamlit UI)
# См. ui/streamlit_app.py и docs/DEVELOPMENT_PLAN.md

class ReviewerAgent:
    """Агент для ручного ревью и подтверждения данных перед заполнением договора"""

    def __init__(self):
        logger.info("Инициализирую ReviewerAgent...")

    def request_review(self, data: dict):
        """Подготовить данные для ручного ревью в UI"""
        raise NotImplementedError("ReviewerAgent.request_review() еще не реализован")
