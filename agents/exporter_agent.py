"""
Exporter Agent - экспорт готового договора в DOCX и PDF.

DOCX уже готов (его создаёт FillerAgent) — агент лишь регистрирует его как
результат. PDF формируется best-effort: при отсутствии конвертера экспорт не
падает, а возвращает pdf=None с предупреждением в лог.
"""

import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


class ExporterAgent:
    """Агент для экспорта готового договора в форматы DOCX и PDF."""

    def __init__(self):
        logger.info("Инициализирую ExporterAgent...")

    def export(self, docx_path: str) -> dict:
        """Экспортировать договор в DOCX и PDF.

        Возвращает {"docx": <путь>, "pdf": <путь|None>}. PDF — best-effort.
        """
        path = Path(docx_path)
        if not path.exists():
            raise FileNotFoundError(f"DOCX-файл не найден: {docx_path}")

        logger.info("Экспортирую договор: %s", docx_path)
        pdf_path = self._to_pdf(path)

        return {"docx": str(path), "pdf": pdf_path}

    @staticmethod
    def _to_pdf(docx_path: Path) -> Optional[str]:
        """Сконвертировать DOCX в PDF рядом с исходником. None при неудаче."""
        pdf_path = docx_path.with_suffix(".pdf")
        try:
            from docx2pdf import convert  # тяжёлая опц. зависимость (Word/Windows)

            convert(str(docx_path), str(pdf_path))
            logger.info("✅ PDF создан: %s", pdf_path)
            return str(pdf_path)
        except Exception as exc:  # noqa: BLE001 — best-effort, не валим экспорт
            logger.warning(
                "PDF не создан (конвертер недоступен: %s). "
                "Установите docx2pdf или reportlab для экспорта в PDF.",
                exc,
            )
            return None