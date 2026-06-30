"""
Pydantic модели для структурирования данных договора
"""

from pydantic import BaseModel, ConfigDict, Field, field_validator
from datetime import date
from typing import Optional, List

# ============================================
# Основные модели данных
# ============================================

class PassportData(BaseModel):
    """Паспортные данные физического лица"""
    name: str = Field(..., description="ФИО")
    passport_series: str = Field(..., description="Серия паспорта (4 цифры)")
    passport_number: str = Field(..., description="Номер паспорта (6 цифр)")
    issued_by: str = Field(..., description="Кем выдан паспорт")
    issue_date: date = Field(..., description="Дата выдачи паспорта")
    
    @field_validator('passport_series')
    @classmethod
    def validate_series(cls, v):
        if not v or len(v) != 4 or not v.isdigit():
            raise ValueError('Серия паспорта должна быть 4 цифры')
        return v
    
    @field_validator('passport_number')
    @classmethod
    def validate_number(cls, v):
        if not v or len(v) != 6 or not v.isdigit():
            raise ValueError('Номер паспорта должен быть 6 цифр')
        return v
    
    @field_validator('issue_date')
    @classmethod
    def validate_date(cls, v):
        if v > date.today():
            raise ValueError('Дата выдачи не может быть в будущем')
        return v
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "Иванов Иван Иванович",
                "passport_series": "1234",
                "passport_number": "567890",
                "issued_by": "МВД РФ",
                "issue_date": "2015-03-20"
            }
        }
    )


class AutoData(BaseModel):
    """Характеристики автомобиля"""
    brand: str = Field(..., description="Марка (Toyota, BMW и т.д.)")
    model: str = Field(..., description="Модель автомобиля")
    vin: str = Field(..., description="VIN код (17 символов)")
    state_number: str = Field(..., description="Государственный номер")
    year: int = Field(..., description="Год выпуска")
    color: str = Field(..., description="Цвет автомобиля")
    
    @field_validator('vin')
    @classmethod
    def validate_vin(cls, v):
        # VIN должен быть 17 символов, без I, O, Q
        if not v or len(v) != 17:
            raise ValueError('VIN должен быть 17 символов')
        if not all(c in 'ABCDEFGHJKLMNPRSTUVWXYZ0123456789' for c in v):
            raise ValueError('VIN содержит недопустимые символы (без I, O, Q)')
        return v.upper()
    
    @field_validator('year')
    @classmethod
    def validate_year(cls, v):
        if v < 1900 or v > 2024:
            raise ValueError('Неверный год выпуска')
        return v
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "brand": "Toyota",
                "model": "Camry",
                "vin": "JT2BF18K0M0000001",
                "state_number": "А123БВ77",
                "year": 2015,
                "color": "Чёрный"
            }
        }
    )


class ContractData(BaseModel):
    """Полные данные договора купли-продажи"""
    seller: PassportData = Field(..., description="Данные продавца")
    buyer: PassportData = Field(..., description="Данные покупателя")
    car: AutoData = Field(..., description="Данные автомобиля")
    price: int = Field(..., gt=0, description="Цена в рублях")
    currency: str = Field(default="RUB", description="Валюта")
    contract_date: date = Field(..., description="Дата заключения договора")
    payment_method: str = Field(..., description="Способ оплаты")
    
    @field_validator('contract_date')
    @classmethod
    def validate_contract_date(cls, v):
        if v > date.today():
            raise ValueError('Дата договора не может быть в будущем')
        return v
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "seller": {
                    "name": "Иванов Иван Иванович",
                    "passport_series": "1234",
                    "passport_number": "567890",
                    "issued_by": "МВД РФ",
                    "issue_date": "2015-03-20"
                },
                "buyer": {
                    "name": "Петров Петр Петрович",
                    "passport_series": "5678",
                    "passport_number": "901234",
                    "issued_by": "МВД РФ",
                    "issue_date": "2014-06-15"
                },
                "car": {
                    "brand": "Toyota",
                    "model": "Camry",
                    "vin": "JT2BF18K0M0000001",
                    "state_number": "А123БВ77",
                    "year": 2015,
                    "color": "Чёрный"
                },
                "price": 1500000,
                "currency": "RUB",
                "contract_date": "2024-01-15",
                "payment_method": "наличные"
            }
        }
    )


# ============================================
# Результаты обработки
# ============================================

class OCRResult(BaseModel):
    """Результат OCR обработки"""
    raw_text: str = Field(..., description="Распознанный текст")
    confidence: float = Field(..., ge=0, le=1, description="Уверенность распознавания")
    page_number: int = Field(default=1, description="Номер страницы")
    timestamp: str = Field(..., description="Время обработки")


class ParserResult(BaseModel):
    """Результат парсинга"""
    extracted_data: dict = Field(..., description="Извлеченные данные")
    confidence_score: float = Field(..., ge=0, le=1, description="Уверенность парсинга")
    errors: List[str] = Field(default_factory=list, description="Ошибки парсинга")


class ValidationResult(BaseModel):
    """Результат валидации"""
    is_valid: bool = Field(..., description="Валидны ли данные")
    errors: List[str] = Field(default_factory=list, description="Ошибки валидации")
    warnings: List[str] = Field(default_factory=list, description="Предупреждения")
    requires_review: bool = Field(..., description="Требует ручного ревью")


# ============================================
# Вспомогательные модели
# ============================================

class ProcessingLog(BaseModel):
    """Логирование этапов обработки"""
    document_id: str
    stage: str
    status: str  # 'started', 'completed', 'failed'
    duration_seconds: float
    timestamp: str
    error: Optional[str] = None
    metadata: dict = Field(default_factory=dict)
