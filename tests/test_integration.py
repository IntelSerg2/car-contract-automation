"""
Интеграционные тесты полного pipeline. См. docs/DEVELOPMENT_PLAN.md (Фаза 5).

Агенты подменяются моками — проверяется именно логика оркестрации, без сети.
"""

from unittest.mock import MagicMock

import pytest

from orchestrator.main import Orchestrator, ProcessingStatus
from models.contract_data import OCRResult, ParserResult, ValidationResult


def _mock_agents(*, is_valid: bool, extracted: dict):
    """Сконструировать набор мок-агентов для оркестратора."""
    ocr = MagicMock()
    ocr.recognize_text.return_value = OCRResult(
        raw_text="ПАСПОРТ ...", confidence=0.95, timestamp="2026-06-30T00:00:00")
    parser = MagicMock()
    parser.parse_text.return_value = ParserResult(
        extracted_data=extracted, confidence_score=0.95, errors=[])
    validator = MagicMock()
    validator.validate.return_value = ValidationResult(
        is_valid=is_valid, errors=[] if is_valid else ["ошибка"],
        warnings=[], requires_review=not is_valid)
    filler = MagicMock()
    filler.fill_template.return_value = "data/outputs/contract.docx"
    exporter = MagicMock()
    exporter.export.return_value = {"docx": "data/outputs/contract.docx", "pdf": None}
    return ocr, parser, validator, filler, exporter


def test_orchestrator_instantiates():
    """Оркестратор создаётся без ошибок."""
    assert Orchestrator() is not None


def test_generate_document_id():
    """Сгенерированный ID документа начинается с doc_."""
    assert Orchestrator()._generate_document_id().startswith("doc_")


async def test_full_pipeline_completes(valid_contract_dict):
    """Валидные данные -> статус COMPLETED, договор заполнен и экспортирован."""
    ocr, parser, validator, filler, exporter = _mock_agents(
        is_valid=True, extracted=valid_contract_dict)
    orch = Orchestrator(ocr=ocr, parser=parser, validator=validator,
                        filler=filler, exporter=exporter)

    result = await orch.process_document("scan.jpg")

    assert result.status == ProcessingStatus.COMPLETED
    assert result.export_results["docx"] == "data/outputs/contract.docx"
    filler.fill_template.assert_called_once_with(valid_contract_dict)
    exporter.export.assert_called_once()


async def test_invalid_data_requires_review(valid_contract_dict):
    """Невалидные данные без auto_approve -> REVIEW_REQUIRED, без заполнения."""
    ocr, parser, validator, filler, exporter = _mock_agents(
        is_valid=False, extracted=valid_contract_dict)
    orch = Orchestrator(ocr=ocr, parser=parser, validator=validator,
                        filler=filler, exporter=exporter)

    result = await orch.process_document("scan.jpg")

    assert result.status == ProcessingStatus.REVIEW_REQUIRED
    assert result.errors
    filler.fill_template.assert_not_called()


async def test_auto_approve_bypasses_review(valid_contract_dict):
    """auto_approve=True завершает обработку даже при ошибках валидации."""
    ocr, parser, validator, filler, exporter = _mock_agents(
        is_valid=False, extracted=valid_contract_dict)
    orch = Orchestrator(ocr=ocr, parser=parser, validator=validator,
                        filler=filler, exporter=exporter)

    result = await orch.process_document("scan.jpg", auto_approve=True)

    assert result.status == ProcessingStatus.COMPLETED
    filler.fill_template.assert_called_once()