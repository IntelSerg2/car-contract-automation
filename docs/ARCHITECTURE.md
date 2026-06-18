# 🏗️ Архитектура системы

> Этот документ описывает целевую архитектуру. Текущий статус реализации см. в
> `CLAUDE.md` и `docs/DEVELOPMENT_PLAN.md`.

## Обзор

Система построена как **мультиагентный pipeline**: документ проходит через
последовательность специализированных агентов, координируемых `Orchestrator`.

```
скан (JPG/PNG)
   → OCRAgent        распознавание текста (Claude Vision)
   → ParserAgent     текст → структурированные поля (Claude)
   → ValidatorAgent  бизнес-правила (VIN, паспорт, цена, даты)
   → ReviewerAgent   ручной ревью/правка через Streamlit (если требуется)
   → FillerAgent     подстановка в DOCX-шаблон
   → ExporterAgent   экспорт в DOCX + PDF
```

## Компоненты

| Компонент | Модуль | Ответственность |
|-----------|--------|------------------|
| Orchestrator | `orchestrator/main.py` | Координация pipeline, статусы обработки, генерация ID |
| OCR Agent | `agents/ocr_agent.py` | Изображение → текст, оценка confidence |
| Parser Agent | `agents/parser_agent.py` | Текст → `ContractData` (структурированный вывод) |
| Validator Agent | `agents/validator_agent.py` | Проверка по `config/validators.py` |
| Reviewer Agent | `agents/reviewer_agent.py` | Ручной ревью в Streamlit UI |
| Filler Agent | `agents/filler_agent.py` | Заполнение `templates/contract_template.docx` |
| Exporter Agent | `agents/exporter_agent.py` | DOCX → PDF |

## Модели данных

Все данные передаются между агентами как Pydantic-модели из
`models/contract_data.py`:

- **Входные/доменные**: `PassportData`, `AutoData`, `ContractData`
- **Результаты этапов**: `OCRResult`, `ParserResult`, `ValidationResult`
- **Служебные**: `ProcessingLog`

## Статусы обработки

`orchestrator.main.ProcessingStatus`: `PENDING` → `OCR_IN_PROGRESS` →
`PARSING_IN_PROGRESS` → `VALIDATION_IN_PROGRESS` →
(`REVIEW_REQUIRED` →) `FILLING_IN_PROGRESS` → `EXPORT_IN_PROGRESS` →
`COMPLETED` | `FAILED`.

## Конфигурация

Вся конфигурация — через `.env` и `config/settings.py` (API-ключи, пороги OCR,
правила валидации, пути, настройки Streamlit/логирования).
