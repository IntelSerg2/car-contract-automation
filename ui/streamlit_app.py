"""
Streamlit-приложение для ревью и редактирования договоров.

Запуск:
    streamlit run ui/streamlit_app.py

Сценарий: загрузка скана -> распознавание (OCR) -> парсинг -> валидация ->
ручная правка полей -> подтверждение -> генерация DOCX (+ PDF). Бизнес-логика
вынесена в чистые хелперы (recognize_and_validate / produce_contract), которые
тестируются без запуска Streamlit; здесь же — только рендер.
"""

import logging
from pathlib import Path

import streamlit as st

logger = logging.getLogger(__name__)


# ----- Чистые хелперы (тестируются без Streamlit) -----

def recognize_and_validate(image_path: str, ocr, parser, validator) -> dict:
    """Прогнать скан через OCR -> Parser -> Validator.

    Возвращает {"ocr", "parser", "data", "validation"}.
    """
    ocr_result = ocr.recognize_text(image_path)
    parser_result = parser.parse_text(ocr_result.raw_text)
    data = parser_result.extracted_data
    validation = validator.validate(data)
    return {
        "ocr": ocr_result,
        "parser": parser_result,
        "data": data,
        "validation": validation,
    }


def produce_contract(data: dict, filler, exporter) -> dict:
    """Заполнить шаблон и экспортировать договор. Возвращает результат экспорта."""
    docx_path = filler.fill_template(data)
    return exporter.export(docx_path)


# ----- Рендер Streamlit -----

def _save_upload(uploaded_file, temp_dir: Path) -> str:
    """Сохранить загруженный файл во временную папку, вернуть путь."""
    temp_dir.mkdir(parents=True, exist_ok=True)
    dest = temp_dir / uploaded_file.name
    dest.write_bytes(uploaded_file.getbuffer())
    return str(dest)


def main() -> None:
    """Точка входа Streamlit-приложения."""
    from config.settings import BASE_DIR
    from agents.ocr_agent import OCRAgent
    from agents.parser_agent import ParserAgent
    from agents.validator_agent import ValidatorAgent
    from agents.reviewer_agent import ReviewerAgent
    from agents.filler_agent import FillerAgent
    from agents.exporter_agent import ExporterAgent

    st.set_page_config(page_title="Автоматизация договоров", layout="wide")
    st.title("🚗 Система автоматизации договоров купли-продажи")

    reviewer = ReviewerAgent()
    temp_dir = Path(BASE_DIR) / "data" / "temp"

    uploaded = st.file_uploader(
        "Загрузите отсканированный документ", type=["jpg", "jpeg", "png"]
    )

    if uploaded is not None:
        st.image(uploaded, caption=uploaded.name, width=400)

        if st.button("🔍 Распознать и проверить"):
            with st.spinner("Распознаю и проверяю документ..."):
                image_path = _save_upload(uploaded, temp_dir)
                try:
                    result = recognize_and_validate(
                        image_path, OCRAgent(), ParserAgent(), ValidatorAgent()
                    )
                    st.session_state["review"] = reviewer.request_review(
                        result["data"], result["validation"]
                    )
                    st.session_state["raw_text"] = result["ocr"].raw_text
                except Exception as exc:  # noqa: BLE001 — показать ошибку в UI
                    st.error(f"Ошибка обработки: {exc}")

    review = st.session_state.get("review")
    if review:
        st.subheader("📄 Распознанный текст")
        st.text_area("OCR", st.session_state.get("raw_text", ""), height=150)

        if review["errors"]:
            st.warning("Найдены ошибки валидации:\n- " + "\n- ".join(review["errors"]))
        else:
            st.success("Данные прошли валидацию")

        st.subheader("✏️ Проверьте и при необходимости поправьте поля")
        edits: dict = {}
        for path in review["editable_fields"]:
            current = _get_by_path(review["data"], path)
            edits[path] = st.text_input(path, value=str(current))

        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ Подтвердить и создать договор"):
                data = reviewer.apply_edits(review["data"], _coerce(edits, review["data"]))
                validation = reviewer.confirm(data)
                if not validation.is_valid:
                    st.error("Данные всё ещё невалидны:\n- "
                             + "\n- ".join(validation.errors))
                else:
                    export = produce_contract(data, FillerAgent(), ExporterAgent())
                    st.success("Договор создан!")
                    _offer_download(export)
        with col2:
            if st.button("❌ Отклонить"):
                reviewer.reject(review["data"], reason="отклонено вручную")
                st.session_state.pop("review", None)
                st.info("Документ отклонён")


def _get_by_path(data: dict, dotted_key: str):
    """Прочитать значение из вложенного словаря по точечному пути."""
    node = data
    for part in dotted_key.split("."):
        node = node[part]
    return node


def _coerce(edits: dict, original: dict) -> dict:
    """Привести строковые правки к исходным типам полей (int — для чисел)."""
    coerced: dict = {}
    for path, value in edits.items():
        old = _get_by_path(original, path)
        if isinstance(old, int) and not isinstance(old, bool):
            try:
                coerced[path] = int(value)
                continue
            except (TypeError, ValueError):
                pass
        coerced[path] = value
    return coerced


def _offer_download(export: dict) -> None:
    """Показать кнопки скачивания готовых файлов."""
    docx_path = export.get("docx")
    if docx_path and Path(docx_path).exists():
        with open(docx_path, "rb") as fh:
            st.download_button("⬇️ Скачать DOCX", fh, file_name=Path(docx_path).name)
    pdf_path = export.get("pdf")
    if pdf_path and Path(pdf_path).exists():
        with open(pdf_path, "rb") as fh:
            st.download_button("⬇️ Скачать PDF", fh, file_name=Path(pdf_path).name)
    elif not pdf_path:
        st.caption("PDF не сгенерирован (установите docx2pdf/reportlab для экспорта в PDF).")


if __name__ == "__main__":
    main()