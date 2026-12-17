# KZP Lab 06 — Реєстр студентів (Варіант № 6)

Python-пакет `kzp_lab06` (`kzp-student-report` v0.1.0) для читання UTF-8 CSV із записами студентів, перетворення й валідації типів, аналізу через базові колекції (`list`, `dict`, `set`, comprehensions) та запису детермінованого текстового звіту.

## Структура проєкту

```text
CPPT_Hnoianko_MI_KI-303_2/
├── .github/workflows/ci.yml    # GitHub Actions (Ubuntu, Windows, macOS)
├── data/input.csv              # Вхідні тестові дані (6 записів, UTF-8)
├── pyproject.toml              # Опис пакета, dev-залежності, CLI, ruff, pytest
├── src/kzp_lab06/
│   ├── __init__.py             # Публічний API пакета
│   ├── errors.py               # Виняток DataError
│   ├── loader.py               # Читання CSV (csv.DictReader) і валідація
│   ├── analysis.py             # Функції відбору, агрегування та summarize
│   ├── reporting.py            # Форматування й запис UTF-8 звіту через with
│   └── cli.py                  # Інтерфейс командного рядка (kzp-lab06)
└── tests/
    ├── test_loader.py          # Тести завантаження та помилок CSV (15 тестів)
    ├── test_analysis.py        # Тести аналізу та summarize (6 тестів)
    └── test_reporting_cli.py   # Тести звіту та CLI (6 тестів)
```

## Формат вхідного CSV

Кодування: **UTF-8**, роздільник — кома (`,`).

| Стовпець | Тип | Обмеження |
| --- | --- | --- |
| `full_name` | `str` | Непорожній рядок (підтримуються поля в лапках із комою) |
| `group` | `str` | Непорожній рядок (нормалізується до верхнього регістру) |
| `year` | `int` | Ціле число в межах `1..6` |
| `average` | `float` | Скінченне число в межах `0.0..100.0` |

## Встановлення та запуск

```powershell
python -m venv .venv
.\.venv\Scripts\activate      # macOS/Linux: source .venv/bin/activate
python -m pip install -e ".[dev]"

# Запуск CLI (поріг за замовчуванням: 90.0)
kzp-lab06 data/input.csv reports/summary.txt
python -m kzp_lab06.cli data/input.csv reports/summary.txt --threshold 90.0
```

> Якщо PowerShell блокує `Activate.ps1`, викликайте `.\.venv\Scripts\python.exe` та `.\.venv\Scripts\ruff.exe` напряму або тимчасово дозвольте скрипти на сесію: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned`.

## Перевірки якості, тести та збірка `wheel`

```powershell
python -m pytest
ruff check
ruff format --check
python -m build

# Перевірка wheel у чистому середовищі без dev-залежностей
python -m venv .venv-wheel
.\.venv-wheel\Scripts\python.exe -m pip install --no-deps dist\kzp_student_report-0.1.0-py3-none-any.whl
.\.venv-wheel\Scripts\kzp-lab06.exe data\input.csv reports\wheel-summary.txt
```

## Коди завершення CLI

* `0` — звіт успішно сформовано.
* `2` — помилка вхідних даних CSV, відсутній файл або некоректний `--threshold` (повідомлення виводиться в `stderr` у UTF-8, вихідний файл не створюється).
* `3` — помилка введення-виведення під час запису звіту (`OSError`).