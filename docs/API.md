# 🔌 API агентов

> ⚠️ Это целевой контракт API. Агенты пока не реализованы (заглушки с
> `NotImplementedError`) — см. `CLAUDE.md`. Сигнатуры ниже могут уточняться по
> мере реализации.

## OCRAgent

```python
from agents.ocr_agent import OCRAgent

ocr = OCRAgent()
result = ocr.recognize_text("path/to/scan.jpg")  # -> OCRResult
result.raw_text     # распознанный текст
result.confidence   # 0..1, цель >= 0.85
```

## ParserAgent

```python
from agents.parser_agent import ParserAgent

parser = ParserAgent()
result = parser.parse_text(ocr_text)  # -> ParserResult
result.extracted_data     # dict / ContractData
result.confidence_score   # 0..1, цель >= 0.90
result.errors             # list[str]
```

## ValidatorAgent

```python
from agents.validator_agent import ValidatorAgent

validator = ValidatorAgent()
result = validator.validate(data)  # -> ValidationResult
result.is_valid
result.errors
result.warnings
result.requires_review
```

## FillerAgent

```python
from agents.filler_agent import FillerAgent

filler = FillerAgent()
docx_path = filler.fill_template(contract_data)  # -> путь к DOCX
```

## ExporterAgent

```python
from agents.exporter_agent import ExporterAgent

exporter = ExporterAgent()
paths = exporter.export(docx_path)  # -> {"docx": ..., "pdf": ...}
```

## Orchestrator

```python
from orchestrator.main import Orchestrator, ProcessingStatus
import asyncio

async def main():
    orch = Orchestrator()
    result = await orch.process_document("scan.jpg", auto_approve=False)
    if result.status == ProcessingStatus.COMPLETED:
        print(result.export_results)

asyncio.run(main())
```
