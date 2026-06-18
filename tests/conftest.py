"""
Общие фикстуры pytest для тестов системы.
"""

import pytest

from models.contract_data import PassportData, AutoData, ContractData


@pytest.fixture
def sample_passport() -> PassportData:
    """Корректные паспортные данные для тестов."""
    return PassportData(
        name="Иванов Иван Иванович",
        passport_series="1234",
        passport_number="567890",
        issued_by="МВД РФ",
        issue_date="2015-03-20",
    )


@pytest.fixture
def sample_auto() -> AutoData:
    """Корректные данные автомобиля для тестов."""
    return AutoData(
        brand="Toyota",
        model="Camry",
        vin="JT2BF18K0M0000001",
        state_number="А123БВ77",
        year=2015,
        color="Чёрный",
    )


@pytest.fixture
def sample_contract(sample_passport, sample_auto) -> ContractData:
    """Полный корректный договор для тестов."""
    buyer = sample_passport.model_copy(update={"name": "Петров Петр Петрович"})
    return ContractData(
        seller=sample_passport,
        buyer=buyer,
        car=sample_auto,
        price=1_500_000,
        contract_date="2024-01-15",
        payment_method="наличные",
    )
