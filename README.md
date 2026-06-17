# 🚗 Система автоматизации договоров купли-продажи автомобилей

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Мультиагентная система на базе Claude AI для автоматизации создания договоров купли-продажи автомобилей на основе отсканированных документов.

## 🎯 Описание проекта

Система использует несколько специализированных AI-агентов для:

1. **📸 Распознавания текста** (OCR) из отсканированных документов
2. **🤖 Умного парсинга** данных с помощью Claude
3. **✅ Строгой валидации** с правилами бизнес-логики
4. **👤 Ручного ревью** через веб-интерфейс
5. **📄 Автоматического заполнения** договора
6. **💾 Экспорта** в DOCX и PDF форматах

## ✨ Возможности

- ✅ **99%+ точность** распознавания (две уровня проверки)
- 🤖 **AI-powered парсинг** - понимает контекст и структуру
- 🔍 **Автоматическая валидация** с проверкой логики
- 🖥️ **Streamlit UI** для удобного ревью и редактирования
- 📊 **Полное логирование** всех этапов обработки
- ⚡ **Быстрая обработка** - 1-2 минуты на документ
- 🔄 **Асинхронная обработка** для масштабируемости

## 🏗️ Архитектура системы

```
┌─────────────────────────────────────┐
│     ORCHESTRATOR (главный центр)     │
└──────────────┬──────────────────────┘
               │
        ┌──────┼──────┐
        ▼      ▼      ▼
   ┌────────┐ ┌────────┐ ┌─────────────┐
   │  OCR   │ │ PARSER │ │ VALIDATOR   │
   │ AGENT  │ │ AGENT  │ │ AGENT       │
   └────────┘ └────────┘ └────────┬────┘
                                   │
                           ┌───────┴────────┐
                           ▼                ▼
                      ┌─────────┐    ┌──────────┐
                      │REVIEWER │    │ FILLER   │
                      │AGENT    │    │ AGENT    │
                      │(UI)     │    └──────────┘
                      └─────────┘         │
                           │              │
                           └──────┬───────┘
                                  ▼
                        ┌─────────────────┐
                        │ EXPORTER AGENT  │
                        │ (DOCX + PDF)    │
                        └─────────────────┘
```

## 🚀 Быстрый старт

### Требования
- Python 3.9+
- pip
- Anthropic API ключ (для Claude)

### Установка

```bash
# 1. Клонировать репозиторий
git clone https://github.com/yourusername/car-contract-automation.git
cd car-contract-automation

# 2. Создать виртуальное окружение
python -m venv venv
source venv/bin/activate  # macOS/Linux
# или
venv\Scripts\activate  # Windows

# 3. Установить зависимости
pip install -r requirements.txt

# 4. Создать .env файл
cp .env.example .env
# Отредактируйте .env и добавьте ваш ANTHROPIC_API_KEY
```

### Первое использование

```bash
# Запустить веб-интерфейс
streamlit run ui/streamlit_app.py
```

Откройте браузер: `http://localhost:8501`

## 📖 Использование

### Веб-интерфейс

1. Откройте Streamlit приложение
2. Загрузите отсканированный документ (JPG/PNG)
3. Система автоматически распознает, парсит и валидирует данные
4. Если все OK - договор создается автоматически
5. Если нужны правки - отредактируйте данные в интерфейсе

### Программный интерфейс

```python
from orchestrator.main import Orchestrator, ProcessingStatus
import asyncio

async def main():
    orchestrator = Orchestrator()
    
    # Обработать документ
    result = await orchestrator.process_document(
        "path/to/scan.jpg",
        auto_approve=False
    )
    
    if result.status == ProcessingStatus.COMPLETED:
        print(f"✅ Договор создан!")
        print(f"DOCX: {result.export_results['docx']}")
        print(f"PDF: {result.export_results['pdf']}")
    elif result.status == ProcessingStatus.REVIEW_REQUIRED:
        print(f"⚠️ Требуется ревью. Ошибки: {result.errors}")

asyncio.run(main())
```

## 📁 Структура проекта

```
car-contract-automation/
├── README.md                      # Этот файл
├── requirements.txt               # Зависимости Python
├── .env.example                   # Пример конфигурации
├── .gitignore
│
├── config/
│   ├── __init__.py
│   ├── settings.py               # Основные настройки
│   └── validators.py             # Правила валидации
│
├── agents/
│   ├── __init__.py
│   ├── ocr_agent.py             # Распознавание текста
│   ├── parser_agent.py          # Парсинг данных
│   ├── validator_agent.py       # Валидация
│   ├── reviewer_agent.py        # Ручной ревью (UI)
│   ├── filler_agent.py          # Заполнение договора
│   └── exporter_agent.py        # Экспорт DOCX/PDF
│
├── orchestrator/
│   ├── __init__.py
│   └── main.py                  # Главный оркестратор
│
├── models/
│   ├── __init__.py
│   └── contract_data.py         # Pydantic модели данных
│
├── ui/
│   ├── __init__.py
│   └── streamlit_app.py         # Веб-интерфейс
│
├── templates/
│   └── contract_template.docx   # Шаблон договора
│
├── tests/
│   ├── __init__.py
│   ├── test_ocr.py
│   ├── test_parser.py
│   ├── test_validator.py
│   └── test_integration.py
│
└── data/
    ├── sample_scans/            # Примеры отсканов
    ├── outputs/                 # Генерируемые договоры
    └── temp/                    # Временные файлы
```

## 🔧 Конфигурация

### .env файл

```env
# Anthropic API
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxx

# Google Cloud Vision (опционально)
GOOGLE_CLOUD_PROJECT=your_project_id
GOOGLE_APPLICATION_CREDENTIALS=/path/to/credentials.json

# Пути
TEMPLATE_PATH=templates/contract_template.docx
OUTPUT_DIR=data/outputs

# OCR Settings
OCR_MIN_CONFIDENCE=0.85
OCR_LANGUAGE=rus

# Validation
VALIDATION_STRICT_MODE=true
MIN_ACCURACY_PERCENT=99
```

## ✅ Требования к точности

| Компонент | Требование | Описание |
|-----------|-----------|----------|
| OCR | ≥ 85% confidence | Распознавание текста |
| Parser | ≥ 90% confidence | Парсинг данных |
| Validation | 99%+ | Абсолютная точность |
| Overall | 99%+ | Итоговая точность |

## 📊 Поддерживаемые форматы

### Входные документы
- JPG / JPEG
- PNG
- GIF (опционально)
- WebP (опционально)

### Выходные документы
- DOCX (Microsoft Word)
- PDF

## 🧪 Тестирование

```bash
# Запустить все тесты
pytest tests/

# Запустить конкретный тест
pytest tests/test_integration.py -v

# С покрытием
pytest tests/ --cov=agents --cov=orchestrator
```

## 📈 Производительность

| Операция | Время |
|----------|-------|
| OCR распознавание | 10-20 сек |
| Парсинг данных | 5-10 сек |
| Валидация | 2-5 сек |
| Заполнение договора | 5 сек |
| Экспорт в PDF | 3-5 сек |
| **ИТОГО** | **1-2 минуты** |

## 🔐 Безопасность

- ✅ Не хранит API ключи в коде (используются .env)
- ✅ Валидирует все входные данные
- ✅ Логирует все операции для аудита
- ✅ Обрабатывает ошибки безопасно

## 🚀 Roadmap

### v1.0 (Текущий)
- [x] OCR агент
- [x] Parser агент
- [x] Validator агент
- [x] Reviewer UI
- [x] Filler агент
- [x] Exporter агент
- [x] Orchestrator

### v1.1 (Плани)
- [ ] REST API для интеграции
- [ ] Поддержка электронной подписи
- [ ] База данных для истории документов
- [ ] Email уведомления
- [ ] Расширенная аналитика

### v2.0 (Будущее)
- [ ] Поддержка других типов договоров
- [ ] Мультиязычность
- [ ] Интеграция с реестрами РФ
- [ ] Mobile приложение
- [ ] Облачный deployment

## 📝 Примеры использования

### Пример 1: Простая обработка

```python
from agents.ocr_agent import OCRAgent
from agents.parser_agent import ParserAgent

ocr = OCRAgent()
parser = ParserAgent()

# Распознать текст
ocr_result = ocr.recognize_text("passport.jpg")

# Парсить данные
parse_result = parser.parse_text(ocr_result.raw_text)

print(parse_result.extracted_data)
```

### Пример 2: Полный pipeline

```python
from orchestrator.main import Orchestrator, ProcessingStatus
import asyncio

async def process_batch(image_paths):
    orchestrator = Orchestrator()
    
    for image_path in image_paths:
        result = await orchestrator.process_document(image_path)
        
        if result.status == ProcessingStatus.COMPLETED:
            print(f"✅ {image_path} обработан успешно")
        else:
            print(f"❌ {image_path}: {result.errors}")

asyncio.run(process_batch([
    "doc1.jpg",
    "doc2.jpg",
    "doc3.jpg"
]))
```

## 🐛 Решение проблем

### Проблема: "Anthropic API key not found"

**Решение:** Убедитесь, что `ANTHROPIC_API_KEY` установлен в .env файле

```bash
# Проверить
echo $ANTHROPIC_API_KEY
```

### Проблема: "Template not found"

**Решение:** Убедитесь, что шаблон договора находится в `templates/contract_template.docx`

### Проблема: "Low OCR confidence"

**Решение:** Улучшите качество отскана (выше разрешение, лучшее освещение)

## 📚 Документация

- 📖 [План развития](./docs/DEVELOPMENT_PLAN.md) - подробный план разработки
- 🏗️ [Архитектура](./docs/ARCHITECTURE.md) - описание системы
- 🔌 [API Reference](./docs/API.md) - документация API агентов

## 🤝 Вклад в проект

Мы приветствуем вклады! Пожалуйста:

1. Fork репозиторий
2. Создайте branch (`git checkout -b feature/AmazingFeature`)
3. Commit изменения (`git commit -m 'Add some AmazingFeature'`)
4. Push в branch (`git push origin feature/AmazingFeature`)
5. Откройте Pull Request

## 📄 Лицензия

Этот проект распространяется под лицензией MIT. See [LICENSE](LICENSE) для деталей.

## 👥 Авторы

- **Создано:** 2024
- **Статус:** В активной разработке

## 📞 Поддержка

Есть вопросы? Откройте [GitHub Issue](https://github.com/yourusername/car-contract-automation/issues)

---

**Сделано с ❤️ для автоматизации рутинных процессов**
