"""
Генератор DOCX-шаблона договора купли-продажи автомобиля.

Создаёт templates/contract_template.docx с плейсхолдерами вида {{ путь }}
(точечные пути к полям ContractData), которые заполняет FillerAgent.

Запуск:
    python templates/build_template.py
"""

import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH

# Windows-консоль по умолчанию cp1251 — включаем UTF-8, чтобы вывод не падал.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

TEMPLATE_PATH = Path(__file__).parent / "contract_template.docx"


def build() -> Path:
    """Сгенерировать шаблон договора и вернуть путь к файлу."""
    doc = Document()

    title = doc.add_heading("ДОГОВОР КУПЛИ-ПРОДАЖИ АВТОМОБИЛЯ", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    subtitle = doc.add_paragraph("от {{ contract_date }}")
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_paragraph(
        "Продавец: {{ seller.name }}, паспорт серия {{ seller.passport_series }} "
        "№ {{ seller.passport_number }}, выдан {{ seller.issued_by }} "
        "{{ seller.issue_date }}, именуемый в дальнейшем «Продавец», с одной стороны,"
    )
    doc.add_paragraph(
        "и Покупатель: {{ buyer.name }}, паспорт серия {{ buyer.passport_series }} "
        "№ {{ buyer.passport_number }}, выдан {{ buyer.issued_by }} "
        "{{ buyer.issue_date }}, именуемый в дальнейшем «Покупатель», с другой стороны,"
    )
    doc.add_paragraph(
        "заключили настоящий договор о нижеследующем:"
    )

    doc.add_heading("1. Предмет договора", level=1)
    doc.add_paragraph(
        "1.1. Продавец передаёт в собственность Покупателя, а Покупатель "
        "принимает и оплачивает транспортное средство со следующими "
        "характеристиками:"
    )

    table = doc.add_table(rows=0, cols=2)
    table.style = "Table Grid"
    for label, placeholder in [
        ("Марка", "{{ car.brand }}"),
        ("Модель", "{{ car.model }}"),
        ("VIN", "{{ car.vin }}"),
        ("Государственный номер", "{{ car.state_number }}"),
        ("Год выпуска", "{{ car.year }}"),
        ("Цвет", "{{ car.color }}"),
    ]:
        row = table.add_row().cells
        row[0].text = label
        row[1].text = placeholder

    doc.add_heading("2. Цена и порядок расчётов", level=1)
    doc.add_paragraph(
        "2.1. Стоимость автомобиля составляет {{ price }} {{ currency }}."
    )
    doc.add_paragraph(
        "2.2. Способ оплаты: {{ payment_method }}."
    )

    doc.add_heading("3. Подписи сторон", level=1)
    doc.add_paragraph("Продавец: {{ seller.name }} _______________")
    doc.add_paragraph("Покупатель: {{ buyer.name }} _______________")

    doc.save(TEMPLATE_PATH)
    return TEMPLATE_PATH


if __name__ == "__main__":
    path = build()
    print(f"✅ Шаблон сохранён: {path}")