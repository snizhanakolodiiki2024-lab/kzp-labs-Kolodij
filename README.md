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
**Запланована версія:** `7.0.0`  
**Гілка:** `lab7`

## Рівень 1 — об'єктна модель

Розпочато перехід від словникового представлення комунальних показників до об'єктно-орієнтованої моделі.

Створено модуль:

```text
src/kzp_lab06/models.py
```

Реалізовано:

- базовий клас `Reading`;
- конструктор `__init__`;
- інкапсуляцію полів;
- `@property` та setter;
- валідацію числових значень;
- незмінний `@dataclass(frozen=True)`;
- підтипи `ElectricityReading` та `WaterReading`;
- наслідування та `super()`;
- поліморфну операцію `cost()`;
- спільний контракт `ReadingProtocol`.

Ієрархія класів:

```text
Reading
├── ElectricityReading
└── WaterReading
```

У модулі `analysis.py` реалізовано функцію:

```python
summarize_readings()
```

Функція виконує поліморфний аналіз без перевірки конкретних підтипів.

Результат представлено незмінним об'єктом `ReadingSummary`, який містить кількість записів, загальну вартість та витрати за лічильниками.

## Тестування рівня 1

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
25 files already formatted
```

Попередня функціональність Lab 6 збережена.

Повний перехід CSV loader, analysis та CLI на об'єктну модель буде виконано на рівні 2.

## Рівень 2 — інженерний

Реалізовано повноцінний перехід застосунку на об'єктно-орієнтовану модель.

### Спеціальні методи

У класі `Reading` реалізовано:

- `__str__`;
- `__repr__`;
- `__eq__`;
- `sort_key()` для впорядкування об'єктів.

Для порівняння з несумісними типами використано `NotImplemented`.

У класі `WaterReading` перевизначено `__repr__` для відображення додаткового тарифу водовідведення.

### Об'єктна обробка CSV

У модулі `loader.py` реалізовано:

```python
_iter_validated_fields()
create_reading()
iter_readings()
load_readings()
```

Збережено формат CSV, UTF-8, валідацію полів та обробку помилок через `DataError`.

Підтипи створюються відповідно до назви лічильника.

Словникові функції Lab 6 залишено для перевірки сумісності та порівняння моделей.

### Об'єктний аналіз

У модулі `analysis.py` реалізовано:

```python
filter_readings_above_threshold()
sum_readings_by_meter()
unique_reading_meters()
total_reading_cost()
max_object_reading()
summarize_object_metrics()
```

Вартість споживання обчислюється поліморфно через `cost()`.

### Формування звіту та CLI

У модулі `report.py` реалізовано:

```python
_render_report()
format_object_report()
```

Основний CLI переведено на об'єктну модель.

Запуск:

```powershell
python -m kzp_lab06.cli data/input.csv reports/lab7-summary.txt
```

Попередній формат зовнішнього текстового звіту збережено.

### Потокова обробка

Модуль `streaming.py` адаптовано до об'єктної моделі.

Збережено:

- генератори;
- потокове читання CSV;
- обробку даних порціями;
- `itertools.islice()`;
- `contextlib.closing()`;
- поліморфне обчислення вартості.

### Сумісність Lab 6 та Lab 7

Порівняно результати словникової та об'єктної моделей на однаковому контрольному CSV.

| Показник | Lab 6 | Lab 7 |
|---|---:|---:|
| Кількість записів | 6 | 6 |
| Унікальних лічильників | 5 | 5 |
| Сумарне споживання | 384.75 | 384.75 |
| Загальна вартість, грн | 2876.81 | 2876.81 |
| Найбільший показник | 125.50 | 125.50 |
| Відібраних записів | 2 | 2 |
| Вартість відібраних записів, грн | 891.00 | 891.00 |

SHA-256 обох звітів:

```text
52AE788B68C63BD542E6323CC87BBE8E63B3354C6B663F0513F76E5A3BD18D47
```

Результат порівняння хешів:

```text
True
```

Незмінність вхідного CSV також підтверджено.

### Тестування рівня 2

| Група тестів | Кількість |
|---|---:|
| Попередні тести Lab 6 | 74 |
| Об'єктна модель | 37 |
| Об'єктний аналіз | 19 |
| Спеціальні методи | 15 |
| Об'єктний loader | 7 |
| Об'єктний звіт та CLI | 8 |
| Об'єктна потокова обробка | 9 |
| Усього | 169 |

Фактичний результат:

```text
169 passed in 2.65s
All checks passed!
29 files already formatted
```

### Пакетування wheel

Виконано збірку:

```powershell
python -m build
```

Успішно створено wheel та source distribution.

Пакет встановлено в окремому чистому віртуальному середовищі без dev-залежностей.

Перевірено:

- встановлення wheel;
- `pip check`;
- запуск CLI поза вихідним проєктом;
- код завершення `0`;
- код завершення `2`;
- відсутність вихідного файла при помилці;
- збіг SHA-256 звіту встановленого пакета з контрольним звітом Lab 6.

На інженерному етапі збережено версію пакета `6.0.0`.

Оновлення версії до `7.0.0` заплановано на рівні 3.

Робота виконується в межах GitHub Issues #42 та #43.

## Рівень 3 — повний цикл

### Версіонування проєкту

У файлі `pyproject.toml` оновлено версію пакета та його опис.

```text
Name: kzp-utility-report
Version: 7.0.0
Summary: Object-oriented utility readings analysis - KZP Lab 7, Variant 9
```

Оновлено документацію модуля `__init__.py`.

Для зворотної сумісності збережено:

- назву пакета `kzp-utility-report`;
- назву Python-модуля `kzp_lab06`;
- CLI entry point `kzp-report`;
- формат вхідного CSV;
- формат зовнішнього текстового звіту.

### Кросплатформний CI

Оновлено workflow:

```text
.github/workflows/python-ci.yml
```

На кожній операційній системі передбачено:

- встановлення Python 3.12;
- встановлення залежностей;
- перевірку версії пакета `7.0.0`;
- запуск pytest;
- Ruff check;
- Ruff format check;
- успішний сценарій CLI;
- перевірку створення звіту;
- помилковий сценарій CLI;
- перевірку відсутності звіту при помилці;
- збірку wheel;
- перевірку та публікацію wheel-артефакту.

Матриця операційних систем:

```text
ubuntu-latest
windows-latest
macos-latest
```

### Пакетування версії 7.0.0

Успішно створено:

```text
kzp_utility_report-7.0.0-py3-none-any.whl
kzp_utility_report-7.0.0.tar.gz
```

Wheel встановлено в окремому чистому віртуальному середовищі без dev-залежностей.

Фактичний результат:

```text
Successfully installed kzp-utility-report-7.0.0
No broken requirements found.
```

Перевірено запуск встановленого CLI поза вихідним проєктом.

| Сценарій | Результат |
|---|---|
| Коректний CSV | Exit code 0 |
| Відсутній CSV | Exit code 2 |
| Створення звіту при помилці | False |

### Локальне тестування

```text
169 passed in 2.23s
All checks passed!
29 files already formatted
```

Попередня функціональність Lab 6 та реалізовані рівні Lab 7 збережені.

Робота виконується в межах GitHub Issue #44.

Фінальний Git-тег `v7.0.0` буде створено після завершення додаткових завдань та об'єднання змін із гілкою `python`.