# Шаблоны договоров

Сюда кладётся DOCX-шаблон договора купли-продажи. По умолчанию
`config/settings.py` ищет файл по пути `templates/contract_template.docx`
(переопределяется переменной `TEMPLATE_PATH` в `.env`).

## Как устроен шаблон

`FillerAgent` (`agents/filler_agent.py`) подставляет значения в плейсхолдеры
шаблона. Рекомендуемый формат плейсхолдеров — `{{ поле }}` (python-docx /
docxtpl), например:

| Плейсхолдер | Источник (модель `ContractData`) |
|-------------|-----------------------------------|
| `{{ seller.name }}` | ФИО продавца |
| `{{ seller.passport_series }}` `{{ seller.passport_number }}` | паспорт продавца |
| `{{ buyer.name }}` | ФИО покупателя |
| `{{ car.brand }}` `{{ car.model }}` | марка / модель авто |
| `{{ car.vin }}` | VIN |
| `{{ car.state_number }}` | гос. номер |
| `{{ car.year }}` | год выпуска |
| `{{ price }}` | цена |
| `{{ contract_date }}` | дата договора |
| `{{ payment_method }}` | способ оплаты |

Полный перечень полей — в `models/contract_data.py`.

## Важно

Сам файл `contract_template.docx` **не закоммичен** — добавьте его локально
(это бинарный файл с конкретной юридической формой). Создайте Word-документ
с нужным текстом договора и плейсхолдерами выше, сохраните как
`templates/contract_template.docx`.
