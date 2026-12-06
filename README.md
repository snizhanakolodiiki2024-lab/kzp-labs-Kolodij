# Лабораторна робота №6

**Дисципліна:** Кросплатформні засоби програмування  
**Варіант:** №9  
**Предметна область:** комунальні показники  
**Python:** 3.12.10  
**Версія:** `6.0.0`  
**Гілка:** `python`

## Основні зміни

У Lab 6 реалізовано Python-застосунок для читання, валідації та аналізу комунальних показників із CSV, формування текстового звіту та запуску через CLI.

Предметну область Lab 1–5 збережено. Python-проєкт розміщено в корені окремої гілки `python`.

Створено:

```text
loader.py
analysis.py
errors.py
report.py
cli.py
streaming.py
benchmark.py
pyproject.toml
```

Java-проєкт Lab 1–5 збережено в окремій гілці `java`. Java та Python фізично розділені й збираються незалежно.

## Python та віртуальне середовище

Конфігурація проєкту:

```text
pyproject.toml
```

Налаштовано:

- пакет `kzp-utility-report`;
- версію `6.0.0`;
- Python 3.11+;
- dev-залежності pytest, Ruff та build;
- CLI entry point `kzp-report`.

Створення середовища:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

## CSV та UTF-8

Для Lab 6 використано CSV-дані попередньої лабораторної роботи.

Вхідний файл:

```text
data/input.csv
```

Заголовок:

```csv
meter,date,value,tariff
```

Поля після перетворення:

```text
meter  -> str
date   -> datetime.date
value  -> float
tariff -> float
```

CSV читається через:

```python
csv.DictReader
Path.open
```

З параметрами:

```python
encoding = "utf-8"
newline = ""
```

Контрольний набір містить 6 записів та 5 унікальних лічильників.

Підтримуються:

- коми;
- подвійні лапки;
- `LF`;
- `CRLF`;
- multiline fields.

## Loader та DataError

Основні функції:

```python
parse_text()
parse_number()
parse_date()
load_records()
iter_records()
```

Перевіряються:

- некоректний заголовок CSV;
- відсутні та зайві поля;
- порожній `meter`;
- неправильні числа;
- неправильні дати;
- від'ємні значення;
- `NaN`;
- `Infinity`;
- `-Infinity`;
- пошкоджений CSV.

Створено власний виняток:

```python
DataError
```

Першопричина зберігається через:

```python
raise DataError(message) from error
```

Приклад повідомлення:

```text
Помилка даних: Рядок 2: поле value має бути числом
```

## Колекції та аналіз даних

Використано:

```python
list
dict
set
```

Основні функції:

```python
filter_above_threshold()
sum_by_meter()
unique_meters()
total_cost()
max_reading()
summarize()
```

Типовий поріг:

```python
DEFAULT_THRESHOLD = 75.0
```

List comprehension:

```python
[record for record in records if float(record["value"]) > threshold]
```

Set comprehension:

```python
{str(record["meter"]) for record in records}
```

Вартість споживання:

```text
cost = value * tariff
```

Функція `summarize()` підтримує:

- типовий параметр `threshold`;
- `*args` через `*metrics`;
- `**kwargs` через `**labels`.

Приклад:

```python
summarize(
    records,
    "value",
    "cost",
    threshold=75.0,
    value="Consumption",
    cost="Cost",
)
```

Результат:

```text
count: 2
Consumption: 206.25
Cost: 891.00
```

## Текстовий звіт та CLI

Основні функції:

```python
display_meter()
format_report()
write_report()
```

Запис звіту виконується через:

```python
with path.open("w", encoding="utf-8", newline="\n") as target:
    target.write(text)
```

Результат має детермінований порядок та форматування чисел до двох знаків після крапки.

CLI підтримує:

```text
input_csv
output_report
--threshold
```

Коди завершення:

| Код | Значення |
|---|---|
| `0` | Успішне виконання |
| `2` | Очікувана помилка |

Вхідний CSV не змінюється.

## Додаткове завдання ⭐

Реалізовано потокову обробку великого CSV без завантаження всіх записів у пам'ять.

Створено:

```text
streaming.py
benchmark.py
```

Основні функції:

```python
iter_records()
analyze_in_memory()
analyze_streaming()
generate_large_csv()
measure()
results_match()
```

Використано:

- `yield`;
- `itertools.islice()`;
- `itertools.cycle()`;
- `contextlib.closing()`;
- `tracemalloc`;
- `perf_counter()`;
- `math.isclose()`.

Запуск експерименту:

```powershell
python -m kzp_lab06.benchmark
```

Контрольний набір:

```text
100000 записів
1024 записи в порції
5 унікальних лічильників
5.58 MiB
```

Фактичне вимірювання:

```text
IN-MEMORY ANALYSIS
Peak memory: 35.268 MiB
Execution time: 4.118 s

STREAMING ANALYSIS
Peak memory: 0.792 MiB
Execution time: 3.153 s
```

Результат:

```text
Results match: True
Memory reduction: 97.75%
Memory ratio: 44.52x
```

Обидва алгоритми отримали однакові результати в межах заданої точності.

Для контрольного набору пікове використання пам'яті Python зменшено на 97.75%.

## Запуск

Усі команди виконуються з кореня проєкту в гілці `python`.

Запуск Python-модуля:

```powershell
python -m kzp_lab06.cli data/input.csv reports/summary.txt
```

Запуск через CLI:

```powershell
kzp-report data/input.csv reports/summary.txt
```

Запуск із власним порогом:

```powershell
kzp-report data/input.csv reports/summary.txt --threshold 100
```

Довідка:

```powershell
kzp-report --help
```

Створюється:

```text
reports/summary.txt
```

Контрольний результат:

```text
Кількість записів: 6
Кількість унікальних лічильників: 5
Сумарне споживання: 384.75
Загальна вартість: 2876.81 грн
Найбільший показник: 125.50

ВІДБІР ЗАПИСІВ: value > 75.00
Кількість відібраних записів: 2
Сумарне споживання: 206.25
Вартість споживання: 891.00 грн
```

## Тестування

Після основної частини Lab 6:

```text
56 passed
```

Після додаткового завдання:

```text
74 passed in 2.93s
```

| Модуль | Кількість тестів |
|---|---:|
| Loader | 22 |
| Analysis | 19 |
| Report | 4 |
| CLI | 11 |
| Streaming | 10 |
| Benchmark | 8 |
| Усього | 74 |

Перевірено:

- читання CSV та UTF-8;
- CSV escaping та multiline fields;
- перетворення типів;
- порожній CSV;
- неправильні числа та дати;
- `NaN` та Infinity;
- відбір за порогом;
- агрегування;
- унікальні значення;
- `*args` та `**kwargs`;
- `DataError` та `__cause__`;
- формування текстового звіту;
- CLI та коди завершення;
- генератори;
- потокову обробку;
- різні розміри порцій;
- генерацію великого CSV;
- еквівалентність алгоритмів;
- вимірювання пам'яті та часу.

## Pytest, Ruff та wheel

Тести:

```powershell
python -m pytest
```

Перевірка якості коду:

```powershell
ruff check .
ruff format --check .
```

Пакування:

```powershell
python -m build
```

Фінальний локальний результат:

```text
74 passed
All checks passed!
```

Wheel:

```text
dist/kzp_utility_report-6.0.0-py3-none-any.whl
```

Source distribution:

```text
dist/kzp_utility_report-6.0.0.tar.gz
```

На інженерному етапі перевірено встановлення wheel в окремому середовищі `.venv-wheel` без dev-залежностей.

Порівняння хешів звітів:

```text
True
```

Після додавання зірочки оновлений wheel успішно зібрано в CI.

## GitHub Actions

Створено окремий workflow:

```text
.github/workflows/python-ci.yml
```

CI налаштовано на:

| ОС | Перевірка |
|---|---|
| Ubuntu | Python checks |
| Windows | Python checks |
| macOS | Python checks |

На кожній ОС виконуються:

- Python 3.12;
- встановлення залежностей;
- 74 тести pytest;
- Ruff check;
- Ruff format check;
- успішний та помилковий сценарії CLI;
- збірка wheel;
- публікація artifacts.

Кожний artifact містить:

```text
kzp_utility_report-6.0.0-py3-none-any.whl
```

Результати CI після фізичного розділення проєктів:

| ОС | Java CI #85 | Python CI #12 |
|---|---|---|
| Ubuntu | Success | Success |
| Windows | Success | Success |
| macOS | Success | Success |

Java CI виконується незалежно в гілці `java`.

Після фізичного розділення обидва workflow успішно пройшли на Ubuntu, Windows та macOS.

У початковому Pull Request #35:

```text
12 successful checks
No conflicts with base branch
```

## GitHub Issues

Для Lab 6 створено:

| Issue | Зміст |
|---|---|
| `#28` | Python-проєкт та віртуальне середовище |
| `#29` | CSV loader, валідація та DataError |
| `#30` | Аналіз даних, колекції та comprehensions |
| `#31` | Формування текстового звіту та CLI |
| `#32` | Pytest, Ruff та пакетування wheel |
| `#33` | Потокова обробка великого CSV |
| `#34` | CI, документація та реліз |

У початковому Pull Request #35:

```text
Closes #28
Closes #29
Closes #30
Closes #31
Closes #32
Closes #33
Closes #34
```

Pull Request #35 успішно об'єднано з `main`.

Усі 7 Issues закрито.

## Підсумок

У Lab 6:

- створено Python-проєкт та віртуальне середовище;
- реалізовано читання та валідацію CSV;
- використано explicit UTF-8;
- використано списки, словники та множини;
- реалізовано comprehensions;
- використано типові параметри, `*args` та `**kwargs`;
- створено власний `DataError`;
- реалізовано аналіз комунальних показників;
- створено детермінований текстовий звіт;
- реалізовано CLI та коди завершення;
- реалізовано потоковий аналіз CSV ⭐;
- виконано benchmark на 100 000 записів ⭐;
- зменшено пікове використання пам'яті на 97.75% ⭐;
- додано 74 автоматизовані тести;
- pytest та Ruff проходять успішно;
- реалізовано пакетування wheel;
- CI налаштовано на Ubuntu, Windows і macOS;
- опубліковано 3 wheel artifacts;
- збережено Java-проєкт Lab 1–5 в окремій гілці `java`;
- фізично розділено Java та Python;
- забезпечено незалежні збірки та CI;
- виконано всі три рівні складності;
- виконано додаткове завдання із зірочкою;
- версію встановлено `6.0.0`.

Історичний Git-тег:

```text
v6.0.0
```

Тег збережено як історичну версію Lab 6 до фізичного розділення проєктів.

Актуальний Python-проєкт розміщено в гілці `python`.

Фізичне розділення Java та Python виконано в межах Issue #38. Pull Request #39 успішно об'єднано з `main`.

---

# Лабораторна робота №7

**Дисципліна:** Кросплатформні засоби програмування

**Варіант:** №9

**Предметна область:** комунальні показники

**Python:** 3.12.10

**Версія:** `7.0.0`

**Робоча гілка:** `lab7`

**Актуальна гілка:** `python`

## Основні зміни

У Lab 7 виконано перехід від словникового представлення комунальних показників до об'єктно-орієнтованої моделі Python.

Предметну область, формат CSV, попередню функціональність, CLI та формат зовнішнього текстового звіту Lab 6 збережено.

Створено:

```text
models.py
resources.py
model_benchmark.py
```

Оновлено:

```text
loader.py
analysis.py
report.py
cli.py
streaming.py
__init__.py
pyproject.toml
.github/workflows/python-ci.yml
.gitignore
```

Попередні словникові функції збережено для забезпечення зворотної сумісності та експериментального порівняння моделей.

Java-проєкт Lab 1–5 розміщено в окремій гілці `java`.

Python-проєкт розміщено в гілці `python`.

Для виконання Lab 7 створено окрему робочу гілку `lab7`.

Pull Request #47 успішно об'єднано з гілкою `python`.

Java та Python фізчно розділені й збираються незалежно.

## Python та віртуальне середовище

Конфігурація проєкту:

```text
pyproject.toml
```

Налаштовано:

- пакет `kzp-utility-report`;
- версію `7.0.0`;
- Python 3.11+;
- dev-залежності pytest, Ruff та build;
- CLI entry point `kzp-report`.

Створення середовища:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

Перевірка версії:

```powershell
python -c "from importlib.metadata import version; print(version('kzp-utility-report'))"
```

Результат:

```text
7.0.0
```

Для зворотної сумісності внутрішню назву Python-модуля `kzp_lab06` залишено без змін.

## CSV та UTF-8

Використано контрольні CSV-дані лабораторної роботи №6.

Вхідний файл:

```text
data/input.csv
```

Заголовок:

```csv
meter,date,value,tariff
```

Поля після перетворення:

```text
meter  -> str
date   -> datetime.date
value  -> float
tariff -> float
```

Контрольний набір містить 6 записів та 5 унікальних лічильників.

Збережено:

- explicit UTF-8;
- `newline=""`;
- `csv.DictReader`;
- quoted fields;
- подвійні лапки;
- коми всередині текстових полів;
- multiline fields;
- `LF`;
- `CRLF`;
- попередні правила валідації;
- обробку помилок через `DataError`.

Вхідний CSV не змінено.

## Рівень 1 — об'єктна модель

Створено модуль:

```text
src/kzp_lab06/models.py
```

Реалізовано базовий клас:

```python
Reading
```

Внутрішні поля:

```text
_meter
_date
_value
_tariff
```

Використано:

- конструктор `__init__`;
- інкапсуляцію;
- `@property`;
- setter-и;
- валідацію властивостей;
- наслідування;
- `super()`;
- поліморфізм;
- `@dataclass(frozen=True)`.

Для числових властивостей перевіряються:

- некоректні типи;
- логічні значення;
- від'ємні значення;
- `NaN`;
- `Infinity`;
- `-Infinity`.

Нульові значення дозволені.

При некоректній зміні властивості попереднє коректне значення зберігається.

### Наслідування та поліморфізм

Ієрархія класів:

```text
Reading
├── ElectricityReading
└── WaterReading
```

Спільна операція:

```python
cost()
```

Для базового показника та електроенергії:

```text
cost = value * tariff
```

Для водопостачання:

```text
cost = value * (tariff + wastewater_tariff)
```

Типове значення додаткового тарифу водовідведення:

```text
wastewater_tariff = 0.0
```

Це дозволяє зберегти контрольні результати Lab 6.

### Dataclass

Створено незмінний підсумковий об'єкт:

```python
@dataclass(frozen=True)
class ReadingSummary:
    count: int
    total_cost: float
    cost_by_meter: tuple[tuple[str, float], ...]
```

Результат містить кількість записів, загальну вартість та витрати за лічильниками.

### Поліморфний аналіз

Створено спільний контракт:

```python
ReadingProtocol
```

Основні члени:

```text
meter
cost()
```

У модулі `analysis.py` реалізовано:

```python
summarize_readings()
```

Функція виконує аналіз без перевірки конкретних підтипів.

### Тестування рівня 1

Створено:

```text
tests/test_models.py
tests/test_object_analysis.py
```

| Група тестів | Кількість |
|---|---:|
| Попередні тести Lab 6 | 74 |
| Об'єктна модель | 37 |
| Поліморфний аналіз | 4 |
| Усього | 115 |

Фактичний результат:

```text
115 passed in 1.79s
All checks passed!
25 files already formatted
```

Python CI #16 — Success.

Коміт:

```text
202e6c3
```

Рівень 1 виконано в межах Issue #41.

## Рівень 2 — інженерний

Виконано перехід основного застосунку на об'єктну модель.

### Спеціальні методи

Реалізовано:

```python
__str__()
__repr__()
__eq__()
sort_key()
```

Для несумісних типів при порівнянні використовується:

```python
NotImplemented
```

У класі `WaterReading` діагностичне представлення враховує додатковий тариф водовідведення.

Впорядкування:

```python
sorted(readings, key=Reading.sort_key)
```

### Об'єктний loader

Основні функції:

```python
_iter_validated_fields()
create_reading()
iter_readings()
load_readings()
```

Тип об'єкта визначається відповідно до назви лічильника.

| Назва лічильника | Тип об'єкта |
|---|---|
| Електролічильник | ElectricityReading |
| Водомір | WaterReading |
| Інші лічильники | Reading |

Для нормалізації назв використовується `casefold()`.

Попередні функції:

```python
iter_records()
load_records()
```

збережено для сумісності з Lab 6.

### Об'єктний аналіз

Основні функції:

```python
filter_readings_above_threshold()
sum_readings_by_meter()
unique_reading_meters()
total_reading_cost()
max_object_reading()
summarize_object_metrics()
```

Типовий поріг:

```python
DEFAULT_THRESHOLD = 75.0
```

List comprehension:

```python
[reading for reading in readings if reading.value > threshold]
```

Set comprehension:

```python
{reading.meter for reading in readings}
```

Вартість обчислюється поліморфно:

```python
reading.cost()
```

Збережено підтримку типових параметрів, `*args` та `**kwargs`.

Приклад:

```python
summarize_object_metrics(
    readings,
    "value",
    "cost",
    threshold=75.0,
    value="Consumption",
    cost="Cost",
)
```

Результат:

```text
count: 2
Consumption: 206.25
Cost: 891.00
```

### Текстовий звіт та CLI

У модулі `report.py` реалізовано:

```python
_render_report()
format_object_report()
```

Основний CLI переведено на об'єктну модель.

Послідовність виконання:

```text
CSV
  -> load_readings()
  -> Reading та підтипи
  -> об'єктний аналіз
  -> format_object_report()
  -> write_report()
```

Збережено:

- детермінований порядок результатів;
- форматування чисел до двох знаків після крапки;
- UTF-8;
- LF;
- екранування спеціальних символів;
- попередній формат зовнішнього звіту.

Заголовок текстового звіту Lab 6 навмисно збережено для забезпечення побайтової сумісності.

Коди завершення:

| Код | Значення |
|---|---|
| `0` | Успішне виконання |
| `2` | Очікувана помилка |

### Потокова обробка

Модуль `streaming.py` адаптовано до об'єктної моделі.

Основні функції:

```python
analyze_dictionary_in_memory()
_analyze_objects()
analyze_in_memory()
analyze_streaming()
```

Використано:

- `yield`;
- `iter_readings()`;
- `itertools.islice()`;
- `contextlib.closing()`;
- поліморфне обчислення вартості.

### Сумісність Lab 6 та Lab 7

| Показник | Lab 6 | Lab 7 |
|---|---:|---:|
| Кількість записів | 6 | 6 |
| Унікальних лічильників | 5 | 5 |
| Сумарне споживання | 384.75 | 384.75 |
| Загальна вартість, грн | 2876.81 | 2876.81 |
| Найбільший показник | 125.50 | 125.50 |
| Відібраних записів | 2 | 2 |
| Відібране споживання | 206.25 | 206.25 |
| Вартість відібраних записів, грн | 891.00 | 891.00 |

SHA-256 контрольних звітів:

```text
52AE788B68C63BD542E6323CC87BBE8E63B3354C6B663F0513F76E5A3BD18D47
```

Результат порівняння:

```text
True
```

Незмінність вхідного CSV:

```text
True
```

Перехід на об'єктну модель не змінив предметні результати та зовнішній формат звіту.

### Тестування рівня 2

Фактичний результат:

```text
169 passed in 2.65s
All checks passed!
29 files already formatted
```

Python CI #17 — Success.

Коміт:

```text
eb0d060
```

На інженерному етапі також перевірено збірку wheel, встановлення пакета в окремому чистому середовищі та запуск CLI поза вихідним проєктом.

Рівень 2 виконано в межах Issues #42 та #43.

## Рівень 3 — повний цикл

### Версіонування

У файлі `pyproject.toml` оновлено:

```toml
version = "7.0.0"
description = "Object-oriented utility readings analysis - KZP Lab 7, Variant 9"
```

Оновлено документацію модуля:

```text
src/kzp_lab06/__init__.py
```

Результат перевірки встановленого пакета:

```text
Name: kzp-utility-report
Version: 7.0.0
Summary: Object-oriented utility readings analysis - KZP Lab 7, Variant 9
```

### Pytest, Ruff та wheel

Тести:

```powershell
python -m pytest
```

Перевірка якості коду:

```powershell
ruff check .
ruff format --check .
```

Пакування:

```powershell
python -m build
```

Успішно створено:

```text
kzp_utility_report-7.0.0-py3-none-any.whl
kzp_utility_report-7.0.0.tar.gz
```

Wheel встановлено в окремому середовищі `.venv-wheel` без dev-залежностей.

Фактичний результат:

```text
Successfully installed kzp-utility-report-7.0.0
No broken requirements found.
```

Перевірено:

| Сценарій | Результат |
|---|---|
| Успішний запуск встановленого CLI | Exit code 0 |
| Помилковий запуск CLI | Exit code 2 |
| Створення звіту при помилці | False |
| Збіг SHA-256 з Lab 6 | True |

### Кросплатформний CI

Оновлено workflow:

```text
.github/workflows/python-ci.yml
```

На кожній операційній системі виконуються:

- встановлення Python 3.12;
- встановлення залежностей;
- перевірка версії пакета;
- pytest;
- Ruff check;
- Ruff format check;
- успішний сценарій CLI;
- перевірка створення звіту;
- помилковий сценарій CLI;
- перевірка відсутності звіту при помилці;
- збірка wheel;
- публікація artifacts.

Фактичний результат рівня 3:

```text
169 passed in 2.21s
All checks passed!
29 files already formatted
```

Python CI #18 — Success.

Опубліковано 3 wheel-артефакти версії `7.0.0`.

Коміт:

```text
8747700
```

Рівень 3 виконано в межах Issue #44.

## Додаткові завдання ⭐

### Розширений Protocol

Реалізовано:

```python
DetailedReadingProtocol
```

Протокол успадковує `ReadingProtocol`.

Спільний контракт:

```text
meter
date
value
tariff
cost()
```

Використано:

```python
@runtime_checkable
```

Функції об'єктного аналізу адаптовано до:

```python
Sequence[DetailedReadingProtocol]
```

Підтримується робота з незалежними класами без обов'язкового наслідування `Reading`.

Мінімальний `ReadingProtocol` збережено.

Створено:

```text
tests/test_protocol.py
```

Результат:

```text
5 passed in 0.04s
174 passed in 2.22s
```

### Власний контекстний менеджер

Створено модуль:

```text
src/kzp_lab06/resources.py
```

Реалізовано клас:

```python
CsvSource
```

Основні методи:

```python
__enter__()
__exit__()
```

Контекстний менеджер інтегровано в `loader.py`:

```python
with CsvSource(path) as source:
    reader = csv.DictReader(source, strict=True)
```

Забезпечено:

- відкриття CSV у режимі читання;
- explicit UTF-8;
- закриття файла після успішного читання;
- закриття файла при виникненні винятку;
- поширення винятків;
- збереження першопричини помилки;
- захист від повторного відкриття активного ресурсу;
- закриття файла при достроковому закритті генератора.

Створено:

```text
tests/test_resources.py
```

Результат:

```text
8 passed in 0.17s
182 passed in 2.14s
```

### Benchmark словникової та об'єктної моделей

Створено:

```text
src/kzp_lab06/model_benchmark.py
```

Попередній модуль `benchmark.py` збережено.

Основні функції:

```python
compare_models()
comparisons_match()
memory_change()
print_measurement()
main()
```

Використано:

- `tracemalloc`;
- `perf_counter()`;
- `@dataclass(frozen=True)`;
- `generate_large_csv()`;
- `measure()`;
- `results_match()`.

Запуск експерименту:

```powershell
python -m kzp_lab06.model_benchmark
```

Контрольний набір:

```text
Records: 100000
Batch size: 1024
CSV size: 5.58 MiB
Unique meters: 5
```

### Експеримент 1 — завантаження даних

Фактичне вимірювання:

```text
DICTIONARY LOADING
Peak memory: 35.037 MiB
Execution time: 1.470 s

OBJECT LOADING
Peak memory: 26.784 MiB
Execution time: 3.267 s
```

| Модель | Пікова пам'ять, MiB | Час, с |
|---|---:|---:|
| Словникова | 35.037 | 1.470 |
| Об'єктна | 26.784 | 3.267 |

Результат:

```text
Object loading memory change: -23.55%
```

Об'єктна модель потребує на 23.55% менше пікової пам'яті під час завантаження, але створення об'єктів у цьому експерименті потребувало більше часу.

### Експеримент 2 — повний аналіз

Фактичне вимірювання:

```text
DICTIONARY IN-MEMORY ANALYSIS
Peak memory: 35.268 MiB
Execution time: 4.451 s

OBJECT IN-MEMORY ANALYSIS
Peak memory: 26.777 MiB
Execution time: 1.941 s

OBJECT STREAMING ANALYSIS
Peak memory: 0.625 MiB
Execution time: 1.854 s
```

| Модель | Пікова пам'ять, MiB | Час, с |
|---|---:|---:|
| Словникова in-memory | 35.268 | 4.451 |
| Об'єктна in-memory | 26.777 | 1.941 |
| Об'єктна streaming | 0.625 | 1.854 |

Результат:

```text
Results match: True
Object analysis memory change: -24.08%
Streaming memory reduction: 97.66%
```

Контрольні результати:

```text
Total consumption: 6412510.50
Total cost: 47947166.91
Unique meters: 5
Exit code: 0
```

Усі три способи аналізу отримали однакові результати в межах заданої числової точності.

Для контрольного набору пікове використання пам'яті зменшено:

- при завантаженні об'єктів — на 23.55%;
- при повному об'єктному аналізі — на 24.08%;
- при потоковому аналізі порівняно з об'єктним in-memory — на 97.66%.

Вимірювання виконано на Windows із Python 3.12.10.

`tracemalloc` вимірює відстежувані Python-алокації, а не всю оперативну пам'ять процесу.

Результати часу залежать від реалізації алгоритмів та середовища виконання.

Створено:

```text
tests/test_model_benchmark.py
```

Результат:

```text
10 passed in 0.42s
192 passed in 2.50s
```

Усі три додаткові завдання виконано в межах Issue #45.

## Запуск

Усі команди виконуються з кореня Python-проєкту в гілці `python`.

Запуск Python-модуля:

```powershell
python -m kzp_lab06.cli data/input.csv reports/summary.txt
```

Запуск через CLI:

```powershell
kzp-report data/input.csv reports/summary.txt
```

Запуск із власним порогом:

```powershell
kzp-report data/input.csv reports/summary.txt --threshold 100
```

Довідка:

```powershell
kzp-report --help
```

Запуск benchmark:

```powershell
python -m kzp_lab06.model_benchmark
```

Контрольний результат:

```text
Кількість записів: 6
Кількість унікальних лічильників: 5
Сумарне споживання: 384.75
Загальна вартість: 2876.81 грн
Найбільший показник: 125.50

ВІДБІР ЗАПИСІВ: value > 75.00
Кількість відібраних записів: 2
Сумарне споживання: 206.25
Вартість споживання: 891.00 грн
```

## Тестування

| Етап | Кількість тестів |
|---|---:|
| Початковий стан Lab 6 | 74 |
| Рівень 1 | 115 |
| Рівень 2 | 169 |
| Рівень 3 | 169 |
| Protocol | 174 |
| Контекстний менеджер | 182 |
| Benchmark моделей | 192 |

Підсумковий розподіл:

| Модуль | Кількість тестів |
|---|---:|
| Loader Lab 6 | 22 |
| Analysis Lab 6 | 19 |
| Report Lab 6 | 4 |
| CLI Lab 6 | 11 |
| Streaming Lab 6 | 10 |
| Benchmark Lab 6 | 8 |
| Models | 37 |
| Object analysis | 19 |
| Special methods | 15 |
| Object loader | 7 |
| Object report та CLI | 8 |
| Object streaming | 9 |
| Protocol | 5 |
| Resources | 8 |
| Model benchmark | 10 |
| Усього | 192 |

Порівняно з Lab 6 додано 118 автоматизованих тестів.

Для додаткових завдань створено 23 автоматизовані тести.

Локальний результат після реалізації зірочки:

```text
192 passed in 2.50s
All checks passed!
34 files already formatted
```

Після фінального merge:

```text
192 passed in 2.58s
All checks passed!
34 files already formatted
```

## Остаточна перевірка пакета

Після реалізації всіх трьох додаткових завдань повторно виконано збірку пакета версії `7.0.0`.

Створено:

```text
kzp_utility_report-7.0.0-py3-none-any.whl
kzp_utility_report-7.0.0.tar.gz
```

Остаточний wheel містить усі програмні модулі, зокрема:

```text
models.py
resources.py
model_benchmark.py
```

Пакет успішно встановлено в окремому чистому віртуальному середовищі без dev-залежностей.

Фактичні результати:

```text
Successfully installed kzp-utility-report-7.0.0
No broken requirements found.
All bonus modules imported successfully
```

| Перевірка | Результат |
|---|---|
| Версія пакета | 7.0.0 |
| Імпорт додаткових модулів | Success |
| Успішний запуск CLI | Exit code 0 |
| Помилковий запуск CLI | Exit code 2 |
| Створення звіту при помилці | False |
| Збіг SHA-256 звітів Lab 6 та Lab 7 | True |
| Незмінність вхідного CSV | True |

Оновлено `.gitignore` для виключення згенерованого великого CSV:

```gitignore
/reports/lab7-large-input.csv
```

Підтверджено коректність остаточної версії пакета, збереження попередньої функціональності та доступність усіх трьох додаткових завдань після незалежного встановлення wheel.

## GitHub Actions

Фактичні результати CI:

| ОС | CI #16 | CI #17 | CI #18 | CI #19 | CI #23 |
|---|---|---|---|---|---|
| Ubuntu | Success | Success | Success | Success | Success |
| Windows | Success | Success | Success | Success | Success |
| macOS | Success | Success | Success | Success | Success |
| Артефакти | 3 | 3 | 3 | 3 | 3 |

Тривалість:

```text
CI #16: 35 s
CI #17: 41 s
CI #18: 32 s
CI #19: 47 s
CI #23: 45 s
```

Основні коміти:

```text
b7c1623 — Preparation
202e6c3 — Level 1
eb0d060 — Level 2
8747700 — Level 3
442fcc6 — Bonus
b40f79f — Bonus CI documentation
399d797 — Merge Pull Request #47
8cfbbdb — Final documentation after merge
```

### Результати CI після додаткових завдань

Python CI #19:

```text
Commit: 442fcc6
Status: Success
Jobs completed: 3
Artifacts: 3
Duration: 47 s
```

### Фінальний CI

Python CI #23:

```text
Commit: 8cfbbdb
Branch: python
Status: Success
Jobs completed: 3
Artifacts: 3
Duration: 45 s
```

Усі фінальні перевірки успішно пройдено на Ubuntu, Windows та macOS.

Java CI виконується незалежно в гілці `java`.

GitHub Actions:

https://github.com/snizhanakolodiiki2024-lab/kzp-labs-Kolodij/actions

## GitHub Issues

Для Lab 7 створено та успішно закрито:

| Issue | Зміст | Статус |
|---|---|---|
| [#40](https://github.com/snizhanakolodiiki2024-lab/kzp-labs-Kolodij/issues/40) | Підготовка проєкту та контрольні результати Lab 6 | Done |
| [#41](https://github.com/snizhanakolodiiki2024-lab/kzp-labs-Kolodij/issues/41) | Об'єктна модель, property, dataclass та поліморфізм | Done |
| [#42](https://github.com/snizhanakolodiiki2024-lab/kzp-labs-Kolodij/issues/42) | Спеціальні методи, модулі та об'єктна обробка CSV | Done |
| [#43](https://github.com/snizhanakolodiiki2024-lab/kzp-labs-Kolodij/issues/43) | Тестування, сумісність, Ruff та пакетування wheel | Done |
| [#44](https://github.com/snizhanakolodiiki2024-lab/kzp-labs-Kolodij/issues/44) | Кросплатформний CI та версіонування | Done |
| [#45](https://github.com/snizhanakolodiiki2024-lab/kzp-labs-Kolodij/issues/45) | Protocol, контекстний менеджер та benchmark | Done |
| [#46](https://github.com/snizhanakolodiiki2024-lab/kzp-labs-Kolodij/issues/46) | Документація та фінальний Pull Request | Done |

У фінальному Pull Request зазначено:

```text
Closes #40
Closes #41
Closes #42
Closes #43
Closes #44
Closes #45
Closes #46
```

Оскільки Pull Request об'єднано з гілкою `python`, а не з основною гілкою `main`, відповідні Issues закрито вручну після завершення всіх перевірок.

Усі сім Issues лабораторної роботи №7 мають статус Done.

Загальний стан Issues репозиторію:

```text
Open: 0
Active: 0
Closed: 38
```

## Фінальний Pull Request

Pull Request:

```text
#47
```

Назва:

```text
Lab 7: Object-oriented Python data processing, cross-platform CI and bonus tasks
```

Цільові гілки:

```text
lab7 -> python
```

Результат:

```text
Merged
6 commits
23 files changed
6 successful checks
No conflicts with base branch
```

Перевірки Pull Request:

| ОС | Push | Pull Request |
|---|---|---|
| Ubuntu | Success | Success |
| Windows | Success | Success |
| macOS | Success | Success |

Merge-коміт:

```text
399d797
```

Після merge виконано синхронізацію локальної гілки `python` та повторне тестування.

Гілки `java` та `main` не змінювалися під час об'єднання Python-проєкту.

## Git-тег

Після завершення програмної частини, об'єднання Pull Request, оновлення документації та успішного CI #23 створено анотований Git-тег:

```text
v7.0.0
```

Команди:

```powershell
git tag -a v7.0.0 -m "Lab 7: Object-oriented Python data processing and bonus tasks"
git push origin v7.0.0
```

Тег вказує на перевірений коміт:

```text
8cfbbdb
```

Попередні Git-теги збережено:

```text
v1.0.0
v2.0.0
v3.0.0
v4.0.0
v5.0.0
v6.0.0
v7.0.0
```

GitHub автоматично сформував архіви вихідного коду для тега `v7.0.0`.

Окремий GitHub Release не створювався.

Остаточне документування створення тега та закриття Issues виконано без перенесення тега та без змін програмного коду.

## Підсумок

У Lab 7:

- збережено предметну область та CSV-дані Lab 6;
- реалізовано об'єктно-орієнтовану модель;
- створено базовий клас Reading;
- використано інкапсуляцію та property;
- реалізовано setter-и та валідацію;
- створено незмінний ReadingSummary;
- реалізовано наслідування та super();
- створено ElectricityReading та WaterReading;
- реалізовано поліморфну операцію cost();
- використано спільний ReadingProtocol;
- реалізовано спеціальні методи;
- реалізовано впорядкування об'єктів;
- адаптовано CSV loader;
- реалізовано об'єктний аналіз;
- адаптовано формування звіту та CLI;
- збережено попередні словникові функції;
- адаптовано потокову обробку;
- збережено обробку DataError;
- підтверджено сумісність звітів через SHA-256;
- підтверджено незмінність вхідного CSV;
- оновлено версію пакета до 7.0.0;
- виконано пакетування wheel;
- перевірено встановлення wheel у чистому середовищі;
- CI успішно пройдено на Ubuntu, Windows та macOS;
- реалізовано розширений Protocol ⭐;
- реалізовано власний контекстний менеджер ⭐;
- виконано benchmark на 100 000 записів ⭐;
- підтверджено еквівалентність результатів аналізу ⭐;
- зменшено пікову пам'ять при завантаженні об'єктів на 23.55% ⭐;
- зменшено пікову пам'ять об'єктного аналізу на 24.08% ⭐;
- зменшено пікову пам'ять потокового аналізу на 97.66% ⭐;
- додано 118 автоматизованих тестів;
- успішно пройдено 192 автоматизовані тести;
- pytest та Ruff проходять успішно;
- реалізовано всі три рівні складності;
- виконано три додаткові завдання;
- Pull Request #47 успішно об'єднано з гілкою `python`;
- фінальний Python CI #23 — Success;
- створено та опубліковано Git-тег `v7.0.0`;
- усі сім Issues #40–#46 закрито;
- оновлено README.md та REPORT.md.

Актуальний Python-проєкт лабораторної роботи №7 розміщено в гілці `python`.

Фінальна версія програмного продукту:

```text
v7.0.0
```

Лабораторну роботу №7 завершено.