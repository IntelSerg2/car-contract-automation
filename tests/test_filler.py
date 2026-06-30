"""
Тесты для FillerAgent — заполнение DOCX-шаблона данными договора.
"""

import os

from docx import Document

from agents.filler_agent import FillerAgent


def _full_text(path: str) -> str:
    """Собрать весь текст документа: параграфы + ячейки таблиц."""
    doc = Document(path)
    parts = [p.text for p in doc.paragraphs]
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                parts.append(cell.text)
    return "\n".join(parts)


def test_fill_creates_file(valid_contract_dict):
    """fill_template создаёт существующий DOCX-файл."""
    path = FillerAgent().fill_template(valid_contract_dict)
    assert os.path.exists(path)
    assert path.endswith(".docx")


def test_no_placeholders_left(valid_contract_dict):
    """После заполнения в документе не остаётся плейсхолдеров {{ }}."""
    path = FillerAgent().fill_template(valid_contract_dict)
    text = _full_text(path)
    assert "{{" not in text and "}}" not in text


def test_values_substituted(valid_contract_dict):
    """Ключевые значения подставлены в документ."""
    path = FillerAgent().fill_template(valid_contract_dict)
    text = _full_text(path)
    assert valid_contract_dict["seller"]["name"] in text
    assert valid_contract_dict["buyer"]["name"] in text
    assert valid_contract_dict["car"]["vin"] in text
    assert str(valid_contract_dict["price"]) in text