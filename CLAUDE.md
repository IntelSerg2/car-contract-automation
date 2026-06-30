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

Реализованы Фазы 2–5 целиком. Все шесть агентов + оркестратор + Streamlit UI
готовы и покрыты тестами (37 тестов, моки Claude — без сетевых вызовов).

| Компонент | Состояние |
|-----------|-----------|
| `models/contract_data.py` — Pydantic-модели (ConfigDict) | ✅ |
| `config/settings.py` — конфиг из `.env` + UTF-8 вывод | ✅ |
| `config/validators.py` — бизнес-правила | ✅ |
| `agents/ocr_agent.py` — Claude Vision, инъекция клиента | ✅ |
| `agents/parser_agent.py` — LLM-парсинг -> ContractData | ✅ |
| `agents/validator_agent.py` — Pydantic + бизнес-правила | ✅ |
| `agents/reviewer_agent.py` — логика ручного ревью | ✅ |
| `agents/filler_agent.py` — заполнение DOCX-шаблона | ✅ |
| `agents/exporter_agent.py` — DOCX (+ PDF best-effort) | ✅ |
| `templates/build_template.py` + `contract_template.docx` | ✅ |
| `orchestrator/main.py` — async pipeline, инъекция агентов | ✅ |
| `ui/streamlit_app.py` — UI ревью и генерации | ✅ |
| `tests/` — 37 тестов (юнит + интеграция), все зелёные | ✅ |

**Открытые задачи (Фаза 6 и доводка):**
- PDF-экспорт пока best-effort: реальную конвертацию включает установка
  `docx2pdf`/`reportlab` (опциональный блок `requirements.txt`).
- Реальные прогоны OCR/Parser требуют валидного `ANTHROPIC_API_KEY` в `.env`
  (в тестах Claude замокан, ключ-плейсхолдер достаточен).
- CI: `.github/workflows/tests.yml` гоняет pytest на Python 3.14.
- Не реализовано из Roadmap: REST API, БД истории, e-подпись.

### Окружение разработки

- venv: `py -3.14 -m venv venv`; активировать `venv\Scripts\Activate.ps1`.
- Зависимости ядра обновлены под Python 3.14 (`anthropic 0.115`, `pydantic 2.13`,
  `python-docx 1.2`); тяжёлые/необязательные вынесены в опциональный блок
  `requirements.txt`.
- `.env` (gitignored) обязателен для импорта пакета. Для тестов достаточно
  плейсхолдер-ключа: реальные вызовы Claude замоканы.
- Тесты: `venv\Scripts\python.exe -m pytest tests/ -q` (конфиг — `pytest.ini`,
  `pythonpath=.`, `asyncio_mode=auto`).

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

✅ SDK обновлён до `anthropic==0.115.0` (поддерживает актуальные модели и
vision). `OCRAgent`/`ParserAgent` принимают `client` в конструкторе (DI):
по умолчанию `anthropic.Anthropic()`, в тестах — мок. `ParserAgent` сейчас
извлекает JSON через `messages.create` + `json.loads` с последующей валидацией
`ContractData`; при желании можно перейти на нативный structured output.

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
