"""
Тесты для OCRAgent — распознавание текста через Claude Vision.

Anthropic-клиент подменяется моком: реальные сетевые вызовы не выполняются.
"""

from unittest.mock import MagicMock

import pytest
from PIL import Image

from agents.ocr_agent import OCRAgent
from models.contract_data import OCRResult


def _make_image(path) -> str:
    Image.new("RGB", (20, 20), "white").save(str(path))
    return str(path)


def _fake_client(text: str) -> MagicMock:
    """Мок Anthropic-клиента: messages.create вернёт один текстовый блок."""
    block = MagicMock()
    block.text = text
    client = MagicMock()
    client.messages.create.return_value = MagicMock(content=[block])
    return client


def test_ocr_agent_instantiates():
    """Агент создаётся без ошибок (с инъекцией мок-клиента)."""
    assert OCRAgent(client=MagicMock()) is not None


def test_recognize_returns_ocrresult(tmp_path):
    """recognize_text возвращает OCRResult с распознанным текстом."""
    img = _make_image(tmp_path / "scan.png")
    client = _fake_client("ПАСПОРТ Иванов Иван Иванович")

    res = OCRAgent(client=client).recognize_text(img)

    assert isinstance(res, OCRResult)
    assert "Иванов" in res.raw_text
    assert 0.0 <= res.confidence <= 1.0
    client.messages.create.assert_called_once()


def test_recognize_passes_image_block(tmp_path):
    """В запрос к Claude передаётся image-блок с base64-данными."""
    img = _make_image(tmp_path / "scan.png")
    client = _fake_client("текст")

    OCRAgent(client=client).recognize_text(img)

    _, kwargs = client.messages.create.call_args
    content = kwargs["messages"][0]["content"]
    types = [block["type"] for block in content]
    assert "image" in types
    image_block = next(b for b in content if b["type"] == "image")
    assert image_block["source"]["type"] == "base64"
    assert image_block["source"]["data"]


def test_recognize_missing_image_raises():
    """Отсутствующий файл изображения — FileNotFoundError."""
    with pytest.raises(FileNotFoundError):
        OCRAgent(client=MagicMock()).recognize_text("nope.png")