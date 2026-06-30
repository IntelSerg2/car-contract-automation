# Реализация агентов pipeline (Фазы 2–5) — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Превратить каркас в рабочую мультиагентную систему: реализовать ValidatorAgent, FillerAgent, ExporterAgent, OCRAgent, ParserAgent и связать их в Orchestrator, с юнит- и интеграционными тестами.

**Architecture:** Каждый агент — отдельный класс с инъекцией зависимостей. Агенты, вызывающие Claude (OCR, Parser), принимают `client` в конструкторе (по умолчанию `anthropic.Anthropic()`), поэтому в тестах подменяются моками — реальные сетевые вызовы в тестах не выполняются. Чистые агенты (Validator, Filler, Exporter) тестируются без сети. Orchestrator склеивает агентов в async pipeline.

**Tech Stack:** Python 3.14, pydantic v2, anthropic SDK (обновлённый), python-docx, pytest / pytest-asyncio / pytest-mock.

## Global Constraints

- Язык кода: комментарии, докстринги, тексты ошибок и логов — **на русском**.
- Каждый агент: `logger = logging.getLogger(__name__)`, логирование начала/конца/ошибок.
- Секреты только через `.env` / `config/settings.py`, не хардкодить.
- Все структуры данных — Pydantic-модели из `models/contract_data.py`, не свободные dict (где это уместно по существующим сигнатурам).
- Модель Claude по умолчанию: `claude-opus-4-8`. SDK — официальный `anthropic`, клиент `anthropic.Anthropic()` (ключ из окружения).
- `config/settings.py` бросает `ValueError` без `ANTHROPIC_API_KEY` → для dev/тестов нужен `.env` с плейсхолдер-ключом (реальные вызовы замоканы).
- Платформа: Windows / PowerShell. Пути с `\`, активация venv `venv\Scripts\Activate.ps1`.
- Коммитить часто, по одному завершённому таску.

---

## File Structure

- `requirements.txt` — модернизировать пины под Python 3.14 (anthropic ↑, pydantic ↑, и т.д.).
- `.env` (gitignored) — dev-конфиг с плейсхолдер ANTHROPIC_API_KEY.
- `tests/conftest.py` — общие фикстуры: валидный `ContractData`-словарь, фикстура окружения.
- `config/validators.py` — дополнить бизнес-правила (год, VIN-чексумма, продавец≠покупатель, даты).
- `agents/validator_agent.py` — ValidatorAgent → `ValidationResult`.
- `agents/filler_agent.py` — FillerAgent: ContractData → заполненный DOCX.
- `templates/contract_template.docx` — генерируется скриптом `templates/build_template.py`.
- `agents/exporter_agent.py` — ExporterAgent: DOCX (+ PDF best-effort).
- `agents/ocr_agent.py` — OCRAgent: изображение → `OCRResult` (Claude Vision, инъекция клиента).
- `agents/parser_agent.py` — ParserAgent: текст → `ParserResult` (Claude, инъекция клиента).
- `orchestrator/main.py` — собрать pipeline в `process_document`.
- `tests/test_*.py` — юнит-тесты на каждый агент + `test_integration.py`.

---

## Task 0: Окружение и зависимости

**Files:**
- Create: `.env` (gitignored)
- Modify: `requirements.txt`

- [ ] **Step 1:** Создать venv: `py -3.14 -m venv venv`
- [ ] **Step 2:** Активировать: `venv\Scripts\Activate.ps1`; обновить pip.
- [ ] **Step 3:** Создать dev `.env` из `.env.example` с `ANTHROPIC_API_KEY=sk-ant-placeholder-dev` (реальные вызовы замоканы в тестах).
- [ ] **Step 4:** Модернизировать пины в `requirements.txt` под Python 3.14 (минимум: anthropic свежий, pydantic ≥2.9, python-docx, pytest-стек, python-dotenv, pillow). Heavy/необязательные (google-cloud-vision, fastapi, streamlit, sqlalchemy) — установить отдельно/позже, не блокировать ядро.
- [ ] **Step 5:** Установить ядро: `pip install anthropic pydantic python-docx python-dotenv pillow pytest pytest-asyncio pytest-mock pytest-cov`.
- [ ] **Step 6:** Smoke: `python -c "import config.settings"` (должно загрузиться без ValueError благодаря `.env`).
- [ ] **Step 7:** Commit `requirements.txt` (НЕ `.env`): `git commit -m "chore: обновить зависимости под Python 3.14"`.

---

## Task 1: ValidatorAgent + бизнес-правила (без API)

**Files:**
- Modify: `config/validators.py`
- Modify: `agents/validator_agent.py`
- Create: `tests/conftest.py`, `tests/test_validator.py`

**Interfaces:**
- Produces: `validate_year(year:int)->list[str]`, `validate_parties(seller:dict, buyer:dict)->list[str]`, `validate_dates(data:dict)->list[str]` в `config/validators.py`.
- Produces: `ValidatorAgent.validate(data: dict) -> ValidationResult` (модель из `models/contract_data.py`). `data` — dict совместимый с `ContractData`.

- [ ] **Step 1: conftest фикстура** — `valid_contract_dict()` возвращает корректный словарь (по примеру из `ContractData.Config.json_schema_extra`).
- [ ] **Step 2: Написать падающие тесты** `tests/test_validator.py`:
```python
from agents.validator_agent import ValidatorAgent
from models.contract_data import ValidationResult

def test_valid_data_passes(valid_contract_dict):
    res = ValidatorAgent().validate(valid_contract_dict)
    assert isinstance(res, ValidationResult)
    assert res.is_valid and not res.errors

def test_price_below_min_fails(valid_contract_dict):
    valid_contract_dict["price"] = 1000
    res = ValidatorAgent().validate(valid_contract_dict)
    assert not res.is_valid and any("Цена" in e for e in res.errors)

def test_same_seller_buyer_fails(valid_contract_dict):
    valid_contract_dict["buyer"] = valid_contract_dict["seller"]
    res = ValidatorAgent().validate(valid_contract_dict)
    assert not res.is_valid
```
- [ ] **Step 3:** Запустить — убедиться, что падают (NotImplementedError).
- [ ] **Step 4:** Дополнить `config/validators.py`: `validate_year`, `validate_parties` (продавец≠покупатель по серия+номер паспорта), `validate_dates` (дата договора ≥ дат выдачи паспортов, не в будущем).
- [ ] **Step 5:** Реализовать `ValidatorAgent.validate`: прогнать `ContractData(**data)` (ловить `ValidationError`→errors), затем бизнес-правила; собрать `ValidationResult(is_valid, errors, warnings, requires_review=not is_valid)`.
- [ ] **Step 6:** Запустить тесты — PASS.
- [ ] **Step 7:** Commit: `feat: реализовать ValidatorAgent и бизнес-правила валидации`.

---

## Task 2: Шаблон договора + FillerAgent (без API)

**Files:**
- Create: `templates/build_template.py`, `templates/contract_template.docx`
- Modify: `agents/filler_agent.py`
- Create: `tests/test_filler.py`

**Interfaces:**
- Produces: `FillerAgent.fill_template(data: dict) -> str` — заполняет DOCX плейсхолдеры `{{seller_name}}`, `{{buyer_name}}`, `{{car_brand}}`, `{{car_model}}`, `{{vin}}`, `{{price}}`, `{{contract_date}}` и т.д.; сохраняет в `OUTPUT_DIR`; возвращает путь.

- [ ] **Step 1:** `templates/build_template.py` — через python-docx сгенерировать `contract_template.docx` с текстом договора и плейсхолдерами `{{field}}`. Запустить, закоммитить .docx.
- [ ] **Step 2: Падающий тест** `tests/test_filler.py`:
```python
from agents.filler_agent import FillerAgent
from docx import Document
import os

def test_fill_creates_file_without_placeholders(valid_contract_dict, tmp_path):
    path = FillerAgent().fill_template(valid_contract_dict)
    assert os.path.exists(path)
    text = "\n".join(p.text for p in Document(path).paragraphs)
    assert "{{" not in text
    assert valid_contract_dict["seller"]["name"] in text
```
- [ ] **Step 3:** Запустить — падает.
- [ ] **Step 4:** Реализовать `FillerAgent.fill_template`: загрузить `TEMPLATE_PATH`, заменить плейсхолдеры в параграфах и таблицах, сохранить в `OUTPUT_DIR` с именем из данных, вернуть путь.
- [ ] **Step 5:** Тесты PASS.
- [ ] **Step 6:** Commit: `feat: шаблон договора + FillerAgent`.

---

## Task 3: ExporterAgent (DOCX + PDF best-effort)

**Files:**
- Modify: `agents/exporter_agent.py`
- Create: `tests/test_exporter.py`

**Interfaces:**
- Produces: `ExporterAgent.export(docx_path: str) -> dict` → `{"docx": <path>, "pdf": <path|None>}`. PDF best-effort (docx2pdf/реportlab); при отсутствии конвертера — `pdf=None` + warning в лог, без падения.

- [ ] **Step 1: Падающий тест** `tests/test_exporter.py`:
```python
from agents.exporter_agent import ExporterAgent

def test_export_returns_docx(tmp_path):
    src = tmp_path / "c.docx"
    from docx import Document; d=Document(); d.add_paragraph("x"); d.save(src)
    res = ExporterAgent().export(str(src))
    assert res["docx"] == str(src)
    assert "pdf" in res
```
- [ ] **Step 2:** Запустить — падает.
- [ ] **Step 3:** Реализовать `export`: вернуть docx-путь; попытаться PDF, при ошибке логировать warning и `pdf=None`.
- [ ] **Step 4:** Тесты PASS.
- [ ] **Step 5:** Commit: `feat: ExporterAgent (DOCX + PDF best-effort)`.

---

## Task 4: OCRAgent (Claude Vision, мок-тесты)

**Files:**
- Modify: `agents/ocr_agent.py`
- Create: `tests/test_ocr.py`

**Interfaces:**
- Produces: `OCRAgent(client=None)`; `recognize_text(image_path: str) -> OCRResult`. Кодирует изображение в base64, шлёт image-блок в `client.messages.create(model="claude-opus-4-8", ...)`, парсит ответ в `OCRResult(raw_text, confidence, timestamp)`.

- [ ] **Step 1: Падающий тест с моком** `tests/test_ocr.py`:
```python
from unittest.mock import MagicMock
from agents.ocr_agent import OCRAgent
from models.contract_data import OCRResult

def test_recognize_returns_ocrresult(tmp_path):
    img = tmp_path / "s.png"
    from PIL import Image; Image.new("RGB",(10,10)).save(img)
    fake = MagicMock()
    fake.messages.create.return_value = MagicMock(
        content=[MagicMock(text="ПАСПОРТ Иванов")])
    res = OCRAgent(client=fake).recognize_text(str(img))
    assert isinstance(res, OCRResult)
    assert "Иванов" in res.raw_text
    fake.messages.create.assert_called_once()
```
- [ ] **Step 2:** Запустить — падает.
- [ ] **Step 3:** Реализовать `OCRAgent`: `__init__(self, client=None)` → `self.client = client or anthropic.Anthropic()`. `recognize_text`: base64-картинка, `messages.create` с image+text, собрать текст из `content`, оценить confidence, вернуть `OCRResult` с `timestamp=datetime.now().isoformat()`.
- [ ] **Step 4:** Тесты PASS.
- [ ] **Step 5:** Commit: `feat: OCRAgent на Claude Vision (+мок-тесты)`.

---

## Task 5: ParserAgent (Claude структурированный вывод, мок-тесты)

**Files:**
- Modify: `agents/parser_agent.py`
- Create: `tests/test_parser.py`

**Interfaces:**
- Produces: `ParserAgent(client=None)`; `parse_text(ocr_text: str) -> ParserResult`. Через Claude извлекает поля в JSON; валидирует против `ContractData`; возвращает `ParserResult(extracted_data, confidence_score, errors)`.

- [ ] **Step 1: Падающий тест с моком** `tests/test_parser.py`: мок возвращает JSON-строку с полями договора; assert `ParserResult`, `extracted_data["price"]` присутствует, `errors==[]`.
- [ ] **Step 2:** Запустить — падает.
- [ ] **Step 3:** Реализовать `ParserAgent`: инъекция клиента; промпт на извлечение полей; `json.loads` ответа; попытка `ContractData(**data)` для оценки confidence/ошибок; вернуть `ParserResult`.
- [ ] **Step 4:** Тесты PASS.
- [ ] **Step 5:** Commit: `feat: ParserAgent (LLM-парсинг + мок-тесты)`.

---

## Task 6: Orchestrator + интеграционный тест

**Files:**
- Modify: `orchestrator/main.py`
- Create: `tests/test_integration.py`

**Interfaces:**
- Consumes: все агенты выше.
- Produces: `Orchestrator(ocr, parser, validator, filler, exporter)` (инъекция для тестов; по умолчанию реальные); `process_document(image_path, auto_approve=False) -> ProcessingResult` проходит OCR→Parser→Validator→(Filler→Exporter если valid|auto_approve), выставляет `status`, `errors`, `export_results`.

- [ ] **Step 1: Падающий интеграционный тест** с замоканными агентами: при валидных данных `status==COMPLETED` и `export_results["docx"]` задан; при невалидных — `status==REVIEW_REQUIRED`.
- [ ] **Step 2:** Запустить — падает.
- [ ] **Step 3:** Реализовать pipeline в `process_document` (async), инъекция агентов в `__init__` со значениями по умолчанию.
- [ ] **Step 4:** Тесты PASS; запустить весь `pytest tests/ -v`.
- [ ] **Step 5:** Commit: `feat: связать агентов в Orchestrator + интеграционные тесты`.

---

## Self-Review notes

- Покрытие Фаз 2–5 (кроме Streamlit UI/ReviewerAgent — вне сегодняшнего scope; Reviewer UI — отдельный план).
- Типы согласованы: агенты возвращают модели из `models/contract_data.py`; Orchestrator оперирует ими.
- Реальные сетевые вызовы в тестах отсутствуют (моки).
- Открытый риск: установка зависимостей на Python 3.14 (Task 0) — при провале пинов модернизировать версии.
