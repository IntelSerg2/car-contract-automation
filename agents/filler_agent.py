"""
Filler Agent - заполнение DOCX-шаблона договора данными.

Подставляет значения в плейсхолдеры вида {{ путь }} (точечные пути к полям
ContractData) и сохраняет готовый договор в OUTPUT_DIR.
"""

import logging
import re
from datetime import datetime
from pathlib import Path

from docx import Document

from config.settings import TEMPLATE_PATH, OUTPUT_DIR

logger = logging.getLogger(__name__)

# Плейсхолдер: {{ seller.name }} с произвольными пробелами внутри.
_PLACEHOLDER_RE = re.compile(r"\{\{\s*([\w.]+)\s*\}\}")


class FillerAgent:
    """Агент для заполнения шаблона договора структурированными данными."""

    def __init__(self, template_path=None, output_dir=None):
        self.template_path = Path(template_path or TEMPLATE_PATH)
        self.output_dir = Path(output_dir or OUTPUT_DIR)
        logger.info("Инициализирую FillerAgent (шаблон: %s)", self.template_path)

    def fill_template(self, data: dict) -> str:
        """Заполнить DOCX-шаблон данными договора, вернуть путь к файлу."""
        logger.info("Начинаю заполнение шаблона договора")

        if not self.template_path.exists():
            raise FileNotFoundError(f"Шаблон не найден: {self.template_path}")

        mapping = self._flatten(data)
        doc = Document(str(self.template_path))

        for paragraph in doc.paragraphs:
            self._replace_in_paragraph(paragraph, mapping)
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    for paragraph in cell.paragraphs:
                        self._replace_in_paragraph(paragraph, mapping)

        self.output_dir.mkdir(parents=True, exist_ok=True)
        out_path = self.output_dir / f"{self._generate_filename(data)}.docx"
        doc.save(str(out_path))

        logger.info("✅ Договор заполнен: %s", out_path)
        return str(out_path)

    # ----- Вспомогательные методы -----

    @classmethod
    def _flatten(cls, data: dict, prefix: str = "") -> dict:
        """Развернуть вложенный словарь в плоский с точечными ключами (значения — строки)."""
        flat: dict = {}
        for key, value in data.items():
            full_key = f"{prefix}.{key}" if prefix else key
            if isinstance(value, dict):
                flat.update(cls._flatten(value, full_key))
            else:
                flat[full_key] = str(value)
        return flat

    @staticmethod
    def _replace_in_paragraph(paragraph, mapping: dict) -> None:
        """Заменить плейсхолдеры в параграфе. Неизвестные ключи остаются как есть."""
        if "{{" not in paragraph.text:
            return
        new_text = _PLACEHOLDER_RE.sub(
            lambda m: mapping.get(m.group(1), m.group(0)), paragraph.text
        )
        if paragraph.runs:
            paragraph.runs[0].text = new_text
            for run in paragraph.runs[1:]:
                run.text = ""
        else:
            paragraph.add_run(new_text)

    @staticmethod
    def _generate_filename(data: dict) -> str:
        """Сформировать имя файла из данных договора."""
        try:
            seller_last = data["seller"]["name"].split()[0]
            buyer_last = data["buyer"]["name"].split()[0]
            vin_tail = data["car"]["vin"][-4:]
            return f"contract_{seller_last}_{buyer_last}_{vin_tail}".lower()
        except (KeyError, IndexError):
            return f"contract_{datetime.now().strftime('%Y%m%d_%H%M%S')}"