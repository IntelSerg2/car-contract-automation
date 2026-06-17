"""
Streamlit приложение для ревью и редактирования договоров
"""

import streamlit as st
import logging

logger = logging.getLogger(__name__)

# TODO: Реализовать Streamlit UI
# См. docs/DEVELOPMENT_PLAN.md для деталей

st.set_page_config(page_title="Автоматизация договоров", layout="wide")

st.title("🚗 Система автоматизации договоров купли-продажи")

st.info("⚠️ Приложение еще в разработке")

st.markdown("""
## Функции (в разработке)

- 📸 Загрузка отсканированных документов
- 🤖 Автоматическое распознавание текста (OCR)
- 📝 Парсинг данных с помощью AI
- ✅ Валидация данных
- 🖊️ Редактирование и ревью
- 📄 Создание договора в DOCX и PDF

## Требования для запуска

1. Установить зависимости: `pip install -r requirements.txt`
2. Создать .env файл с API ключами
3. Запустить: `streamlit run ui/streamlit_app.py`
""")
