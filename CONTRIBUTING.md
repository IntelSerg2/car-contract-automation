# 🤝 Руководство для разработчиков

Спасибо за интерес к проекту! Вот как вы можете помочь.

## 📋 Процесс разработки

### 1. Подготовка окружения

```bash
# Клонировать репозиторий
git clone https://github.com/yourusername/car-contract-automation.git
cd car-contract-automation

# Создать виртуальное окружение
python -m venv venv
source venv/bin/activate  # Linux/macOS
# или
venv\Scripts\activate  # Windows

# Установить зависимости для разработки
pip install -r requirements.txt
pip install pytest pytest-cov black flake8 mypy

# Создать .env файл
cp .env.example .env
# Добавить ваши API ключи
```

### 2. Структура веток

- `main` - production-ready код
- `develop` - development версия
- `feature/*` - новые функции
- `bugfix/*` - исправления ошибок
- `docs/*` - документация

### 3. Процесс разработки

```bash
# Создать branch для новой фишки
git checkout -b feature/awesome-feature develop

# Сделать изменения
# ... ваш код ...

# Запустить тесты
pytest tests/

# Запустить линтер
flake8 .

# Форматировать код
black .

# Сделать commit
git commit -m "Add awesome feature (#123)"

# Отправить в GitHub
git push origin feature/awesome-feature

# Создать Pull Request
# На GitHub: Compare & pull request
```

## 🧪 Тестирование

### Запуск тестов

```bash
# Все тесты
pytest tests/

# С покрытием
pytest tests/ --cov=agents --cov=orchestrator

# Конкретный файл
pytest tests/test_parser.py -v

# Асинхронные тесты
pytest tests/ -k async
```

### Написание тестов

```python
# tests/test_my_feature.py
import pytest
from my_module import MyClass

@pytest.fixture
def my_instance():
    return MyClass()

def test_feature_basic(my_instance):
    result = my_instance.do_something()
    assert result is True

@pytest.mark.asyncio
async def test_async_feature():
    result = await async_function()
    assert result == expected_value
```

### Требования к покрытию

- Минимум 80% покрытия кода тестами
- Все критические пути должны быть протестированы
- Edge cases должны быть учтены

## 📝 Стиль кода

### Python Style Guide: PEP 8

```python
# ✅ Хорошо
def process_document(image_path: str) -> ProcessingResult:
    """Process a document and return result."""
    logger.info(f"Processing: {image_path}")
    result = _do_processing(image_path)
    return result

# ❌ Плохо
def process_document(img):
    result = do_processing(img)
    return result
```

### Форматирование с Black

```bash
black .
```

### Проверка типов с mypy

```bash
mypy agents/
```

## 📚 Документирование кода

### Docstrings

```python
def extract_passport_data(text: str) -> Dict[str, str]:
    """
    Извлечь данные паспорта из текста.
    
    Args:
        text: Распознанный OCR текст
    
    Returns:
        Словарь с паспортными данными
    
    Raises:
        ValueError: Если паспортные данные не найдены
    
    Example:
        >>> data = extract_passport_data("Серия: 1234 Номер: 567890")
        >>> data['series']
        '1234'
    """
```

### Комментарии

```python
# Используйте комментарии для ПОЧЕМУ, не ДЛЯ ЧЕГО

# ✅ Хорошо
# Используем кэш для уменьшения нагрузки на API
cached_result = get_from_cache(key)

# ❌ Плохо
# Получить результат из кэша
cached_result = get_from_cache(key)
```

## 🐛 Баг-репорты

### Когда создавать issue

1. Вы нашли баг в коде
2. Документация неточна или отсутствует
3. Есть предложение по улучшению

### Формат issue

```markdown
## Описание
Краткое описание проблемы

## Шаги воспроизведения
1. Сделать X
2. Затем Y
3. Наблюдать Z

## Ожидаемое поведение
Должно быть A

## Фактическое поведение
Получается B

## Окружение
- OS: Ubuntu 20.04
- Python: 3.9
- Версия проекта: v1.0
```

## 📖 Создание Pull Request

### Перед отправкой

- [ ] Код следует PEP 8
- [ ] Все тесты проходят
- [ ] Покрытие ≥ 80%
- [ ] Документация обновлена
- [ ] Нет конфликтов с основной веткой

### Описание PR

```markdown
## Описание
Краткое описание изменений

## Связанные issues
Closes #123

## Тип изменения
- [ ] Баг фикс
- [ ] Новая фишка
- [ ] Breaking change
- [ ] Обновление документации

## Тестирование
Описание проведенного тестирования

## Скриншоты (если применимо)
```

## 💬 Общение

- 📧 Email: your-email@example.com
- 🐙 GitHub Issues: для баг-репортов
- 💬 Discussions: для идей и вопросов

## 📜 Лицензия

Внося вклад в проект, вы соглашаетесь с лицензией MIT.

---

**Спасибо за вклад! 🎉**
