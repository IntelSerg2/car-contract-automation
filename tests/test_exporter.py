"""
Тесты для ExporterAgent — экспорт договора в DOCX (+ PDF best-effort).
"""

import pytest
from docx import Document

from agents.exporter_agent import ExporterAgent


def _make_docx(path) -> str:
    doc = Document()
    doc.add_paragraph("Договор купли-продажи")
    doc.save(str(path))
    return str(path)


def test_export_returns_docx_path(tmp_path):
    """export возвращает путь к исходному DOCX и ключ pdf."""
    src = _make_docx(tmp_path / "contract.docx")
    res = ExporterAgent().export(src)
    assert res["docx"] == src
    assert "pdf" in res  # pdf может быть None, если конвертер недоступен


def test_export_missing_file_raises():
    """Экспорт несуществующего файла — FileNotFoundError."""
    with pytest.raises(FileNotFoundError):
        ExporterAgent().export("does_not_exist.docx")