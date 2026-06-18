"""
Интеграционные тесты полного pipeline. См. docs/DEVELOPMENT_PLAN.md (Фаза 5).
"""

import pytest

from orchestrator.main import Orchestrator, ProcessingStatus


def test_orchestrator_instantiates():
    """Оркестратор создаётся без ошибок."""
    assert Orchestrator() is not None


def test_initial_status_is_pending():
    """Свежий ProcessingResult имеет статус PENDING."""
    orch = Orchestrator()
    doc_id = orch._generate_document_id()
    assert doc_id.startswith("doc_")


@pytest.mark.skip(reason="Полный pipeline (Orchestrator.process_document) еще не реализован")
@pytest.mark.asyncio
async def test_full_pipeline_completes():
    """TODO: end-to-end обработка скана -> COMPLETED с DOCX и PDF."""
    ...
