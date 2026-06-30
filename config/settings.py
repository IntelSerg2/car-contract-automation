"""
Конфигурация приложения для системы автоматизации договоров
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Загрузить .env файл
load_dotenv()

# На Windows консоль по умолчанию использует cp1251, из-за чего русский текст и
# emoji в логах/выводе падают с UnicodeEncodeError. Принудительно включаем UTF-8.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

# ============================================
# Основные пути
# ============================================
BASE_DIR = Path(__file__).parent.parent
TEMPLATE_PATH = BASE_DIR / os.getenv('TEMPLATE_PATH', 'templates/contract_template.docx')
OUTPUT_DIR = BASE_DIR / os.getenv('OUTPUT_DIR', 'data/outputs')
SAMPLE_SCANS_DIR = BASE_DIR / os.getenv('SAMPLE_SCANS_DIR', 'data/sample_scans')
LOG_DIR = BASE_DIR / 'logs'

# Создать директории если их нет
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)

# ============================================
# Anthropic API
# ============================================
ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY')
if not ANTHROPIC_API_KEY:
    raise ValueError("❌ ANTHROPIC_API_KEY не установлен в .env файле")

# ============================================
# Google Cloud Vision (опционально)
# ============================================
GOOGLE_CLOUD_PROJECT = os.getenv('GOOGLE_CLOUD_PROJECT')
GOOGLE_APPLICATION_CREDENTIALS = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')

# ============================================
# OCR Settings
# ============================================
OCR_MIN_CONFIDENCE = float(os.getenv('OCR_MIN_CONFIDENCE', '0.85'))
OCR_LANGUAGE = os.getenv('OCR_LANGUAGE', 'rus')
OCR_TIMEOUT_SECONDS = int(os.getenv('OCR_TIMEOUT_SECONDS', '60'))

# ============================================
# Validation Settings
# ============================================
VALIDATION_STRICT_MODE = os.getenv('VALIDATION_STRICT_MODE', 'true').lower() == 'true'
MIN_ACCURACY_PERCENT = int(os.getenv('MIN_ACCURACY_PERCENT', '99'))
ENABLE_CUSTOM_RULES = os.getenv('ENABLE_CUSTOM_RULES', 'true').lower() == 'true'

# ============================================
# Streamlit Settings
# ============================================
STREAMLIT_THEME = os.getenv('STREAMLIT_THEME', 'light')
MAX_UPLOAD_SIZE_MB = int(os.getenv('MAX_UPLOAD_SIZE_MB', '10'))
STREAMLIT_SERVER_PORT = int(os.getenv('STREAMLIT_SERVER_PORT', '8501'))

# ============================================
# Logging
# ============================================
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = LOG_DIR / os.getenv('LOG_FILE', 'app.log')

# ============================================
# Database (опционально)
# ============================================
DATABASE_URL = os.getenv('DATABASE_URL')
ENABLE_DATABASE = os.getenv('ENABLE_DATABASE', 'false').lower() == 'true'

# ============================================
# Email Notifications (опционально)
# ============================================
SMTP_SERVER = os.getenv('SMTP_SERVER')
SMTP_PORT = int(os.getenv('SMTP_PORT', '587'))
SMTP_USER = os.getenv('SMTP_USER')
SMTP_PASSWORD = os.getenv('SMTP_PASSWORD')
NOTIFICATION_EMAIL = os.getenv('NOTIFICATION_EMAIL')

# ============================================
# Environment
# ============================================
ENVIRONMENT = os.getenv('ENVIRONMENT', 'development')
DEBUG = ENVIRONMENT == 'development'

# ============================================
# Validation Rules
# ============================================
VALIDATION_RULES = {
    'min_price': 50000,
    'max_price': 10000000,
    'min_car_year': 1900,
    'max_car_year': 2024,
}

# ============================================
# Print configuration info
# ============================================
if DEBUG:
    print("=" * 50)
    print("🔧 КОНФИГУРАЦИЯ ПРИЛОЖЕНИЯ")
    print("=" * 50)
    print(f"Environment: {ENVIRONMENT}")
    print(f"Base Dir: {BASE_DIR}")
    print(f"Template: {TEMPLATE_PATH}")
    print(f"Output Dir: {OUTPUT_DIR}")
    print(f"OCR Confidence threshold: {OCR_MIN_CONFIDENCE:.1%}")
    print(f"Strict validation: {VALIDATION_STRICT_MODE}")
    print("=" * 50)
