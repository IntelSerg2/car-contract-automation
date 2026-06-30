"""
Тесты UI-слоя: чистые хелперы streamlit_app тестируются без запуска Streamlit.
Сам рендер (main) проверяется только на импортируемость.
"""

from unittest.mock import MagicMock

from ui import streamlit_app as app
from models.contract_data import OCRResult, ParserResult, ValidationResult


def test_module_exposes_main():
    """Модуль импортируется и предоставляет точку входа main()."""
    assert callable(app.main)


def test_recognize_and_validate_runs_pipeline(valid_contract_dict):
    """recognize_and_validate прогоняет OCR -> Parser -> Validator."""
    ocr = MagicMock()
    ocr.recognize_text.return_value = OCRResult(
        raw_text="текст", confidence=0.95, timestamp="2026-06-30T00:00:00")
    parser = MagicMock()
    parser.parse_text.return_value = ParserResult(
        extracted_data=valid_contract_dict, confidence_score=0.95, errors=[])
    validator = MagicMock()
    validator.validate.return_value = ValidationResult(
        is_valid=True, errors=[], warnings=[], requires_review=False)

    res = app.recognize_and_validate("scan.jpg", ocr, parser, validator)

    assert res["data"] == valid_contract_dict
    assert res["validation"].is_valid
    ocr.recognize_text.assert_called_once_with("scan.jpg")


def test_produce_contract_fills_and_exports(valid_contract_dict):
    """produce_contract заполняет шаблон и экспортирует результат."""
    filler = MagicMock()
    filler.fill_template.return_value = "out/contract.docx"
    exporter = MagicMock()
    exporter.export.return_value = {"docx": "out/contract.docx", "pdf": None}

    res = app.produce_contract(valid_contract_dict, filler, exporter)

    assert res["docx"] == "out/contract.docx"
    filler.fill_template.assert_called_once_with(valid_contract_dict)
    exporter.export.assert_called_once_with("out/contract.docx")