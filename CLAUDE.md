# CLAUDE.md

Guidance for Claude Code (and other AI agents) working in this repository.

## Что это за проект

Мультиагентная система на Python для автоматизации создания **договоров купли-продажи
автомобилей** из отсканированных документов. Сканы паспортов/ПТС распознаются,
парсятся в структурированные данные, валидируются, при необходимости правятся
человеком через веб-интерфейс, затем подставляются в DOCX-шаблон и экспортируются
в DOCX/PDF.

Язык проекта — русский (комментарии, докстринги, сообщения логов и UI на русском).
Сохраняй этот стиль при написании нового кода.

## Текущее состояние (важно)

Проект на **ранней стадии**. Несмотря на оптимистичные галочки в `README.md` и
`docs/DEVELOPMENT_PLAN.md`, реально готова только **Фаза 1 (каркас)**:

| Готово | Не готово (заглушки/`NotImplementedError`) |
|--------|---------------------------------------------|
| `models/contract_data.py` — Pydantic-модели | `agents/ocr_agent.py` |
| `config/settings.py` — конфигурация из `.env` | `agents/parser_agent.py` |
| Структура пакетов, `requirements.txt` | `agents/validator_agent.py` |
| | `agents/reviewer_agent.py` |
| | `agents/filler_agent.py` |
| | `agents/exporter_agent.py` |
| | `orchestrator/main.py` (есть каркас, pipeline = TODO) |
| | `ui/streamlit_app.py` (заглушка) |
| | тесты в `tests/` (только заглушки) |

**Ближайший шаг по плану — Фаза 2: реализация `OCRAgent` и `ParserAgent`** (см.
`docs/DEVELOPMENT_PLAN.md`). Порядок разработки агентов:
OCR → Parser → Validator → Reviewer(UI) → Filler → Exporter → Orchestrator.

## Архитектура

Pipeline координируется классом `Orchestrator` (`orchestrator/main.py`):

```
скан (JPG/PNG)
   → OCRAgent        распознавание текста (Claude Vision)
   → ParserAgent     текст → структурированные поля (Claude)
   → ValidatorAgent  бизнес-правила (VIN, паспорт, цена, даты)
   → ReviewerAgent   ручной ревью/правка через Streamlit (если нужно)
   → FillerAgent     подстановка в DOCX-шаблон
   → ExporterAgent   экспорт в DOCX + PDF
```

Все структуры данных — Pydantic-модели в `models/contract_data.py`
(`PassportData`, `AutoData`, `ContractData`, плюс `OCRResult`, `ParserResult`,
`ValidationResult`, `ProcessingLog`). Новые агенты должны принимать/возвращать
именно эти модели, а не свободные dict'ы.

Пороги уверенности (из `config/settings.py`): OCR ≥ 0.85, Parser ≥ 0.90,
итоговая валидация — цель 99%.

## Команды

```bash
# Окружение
python -m venv venv
venv\Scripts\activate            # Windows (PowerShell: venv\Scripts\Activate.ps1)
pip install -r requirements.txt

# Конфигурация (обязательно — иначе config/settings.py бросит ValueError)
copy .env.example .env           # Windows
#   затем впишите ANTHROPIC_API_KEY

# Запуск UI
streamlit run ui/streamlit_app.py

# Тесты
pytest tests/ -v
pytest tests/ --cov=agents --cov=orchestrator
pytest tests/test_parser.py -v   # один файл

# Форматирование / линт / типы (инструменты в requirements.txt)
black .
flake8 .
mypy .
```

> `config/settings.py` выполняет `raise ValueError`, если `ANTHROPIC_API_KEY`
> не задан, и создаёт `data/outputs/` и `logs/` при импорте. Любой импорт пакета
> требует валидного `.env`.

## Работа с Claude API

Этот проект вызывает Claude. При реализации агентов:

- Используй официальный SDK **`anthropic`** (он уже в `requirements.txt`), а не
  сырой HTTP.
- Модель по умолчанию — **`claude-opus-4-8`**. У неё есть vision (нужно для OCR)
  и адаптивное мышление (`thinking={"type": "adaptive"}`). Меняй модель только
  если об этом явно попросят.
- **OCRAgent**: передавай изображение как image-блок (base64) в `messages.create`
  с инструкцией извлечь текст. Возвращай `OCRResult` (raw_text + confidence).
- **ParserAgent**: для извлечения полей используй **структурированный вывод** —
  `client.messages.parse(..., output_format=ContractData)` (Pydantic-модель
  валидирует ответ автоматически). Это надёжнее, чем парсить текст вручную.
- Ключ читается из окружения — клиент создавай как `anthropic.Anthropic()`
  (он сам подхватит `ANTHROPIC_API_KEY`), не передавай ключ строкой в коде.
- Парси `input`/JSON из ответов через `json.loads`, не сравнивай сырые строки.

⚠️ Текущий пин `anthropic==0.28.0` в `requirements.txt` старый и **не
поддерживает** `messages.parse()` / адаптивное мышление / актуальные модели.
Перед реализацией агентов обнови SDK до свежей версии (и согласуй это с
владельцем проекта).

## Конвенции

- Комментарии, докстринги, тексты ошибок и логов — **на русском**.
- Каждый агент — класс с `logger = logging.getLogger(__name__)` и логированием
  начала/конца/ошибок (см. `agents/ocr_agent.py` как образец стиля заглушки).
- Не хардкодь секреты — только через `.env` / `config/settings.py`.
- Не коммить реальные сканы, `.env`, `credentials.json`, логи (см. `.gitignore`).

## Структура каталогов

```
agents/         шесть агентов pipeline (пока заглушки, кроме каркаса OCR)
config/         settings.py (конфиг из .env) + validators.py (правила валидации)
models/         Pydantic-модели данных договора
orchestrator/   main.py — координатор pipeline
ui/             streamlit_app.py — веб-интерфейс ревью
templates/      DOCX-шаблон договора (см. templates/README.md)
tests/          pytest-тесты (заглушки)
data/           sample_scans/ (вход), outputs/ (выход), temp/ (gitignored)
docs/           DEVELOPMENT_PLAN.md, ARCHITECTURE.md, API.md
```

## Git / окружение

- Основная ветка: `main`. Remote `origin` →
  `https://github.com/IntelSerg2/car-contract-automation`.
- Платформа разработки: Windows (PowerShell). Учитывай пути с `\` и команды
  активации venv для Windows.
