# CPPT_Hnoianko_MI_KI-303_2 — Лабораторна робота № 7

Об'єктно-орієнтована обробка реєстру студентів (**варіант № 6**) на Python із використанням `@property`, `@dataclass(frozen=True)`, спеціальних методів, наслідування, структурної типізації (`Protocol`), власного контекстного менеджера, `pytest`, `ruff`, пакування у `wheel` та кросплатформного GitHub Actions CI.

- **Репозиторій:** https://github.com/S1nori/CPPT_Hnoianko_MI_KI-303_2
- **Пакет / версія:** `kzp-oop-report` `0.2.0` (тег `v0.2.0`)
- **Pull Request:** https://github.com/S1nori/CPPT_Hnoianko_MI_KI-303_2/pull/14
- **GitHub Actions (CI):** https://github.com/S1nori/CPPT_Hnoianko_MI_KI-303_2/actions/runs/50160374878
- **Детальний звіт:** [`REPORT.md`](REPORT.md)

## Предметна область (варіант № 6)

- **Вхідний CSV (`data/input.csv`, UTF-8):** `full_name,group,year,average` (формат збережено з ЛР № 6 без змін).
- **Базова сутність:** `Learner` з інкапсульованим станом (`_full_name`, `_group`, `_year`, `_average`), нормалізацією рядків, `@property`/setter-валідацією та спеціальними методами (`__str__`, `__repr__`, `__eq__`, `__lt__`).
- **Підтипи** (обираються в `loader.py` за курсом):
  - `Bachelor` (1–4 курс): `rating() = round(average * 0.9 + year * 2.0, 2)`
  - `Master` (5–6 курс): `rating() = round(average * 1.0 + year * 1.5, 2)`
- **Спільний протокол:** `Rateable(Protocol)` із властивостями `full_name`, `group`, `average` і методом `rating() -> float`.
- **Підсумок:** незмінний `@dataclass(frozen=True)` `RegistrySummary` (зберігає базові показники ЛР № 6 і поліморфний рейтинг груп).
- **Контекстний менеджер:** `ManagedReportWriter` — безпечно записує UTF-8 звіт і гарантовано закриває файловий потік навіть при винятку.

## Структура проєкту

```text
CPPT_Hnoianko_MI_KI-303_2/
├── .github/workflows/ci.yml        # Матриця CI: Ubuntu, Windows, macOS + wheel-артефакти
├── data/
│   ├── input.csv                   # Контрольні вхідні дані (6 записів)
│   └── lab06_baseline_summary.txt  # Еталонний звіт ЛР № 6 для тесту сумісності
├── src/kzp_lab07/
│   ├── __init__.py                 # Публічний API пакета
│   ├── errors.py                   # Власний виняток DataError(ValueError)
│   ├── models.py                   # Rateable, Learner, Bachelor, Master, RegistrySummary
│   ├── loader.py                   # Читання UTF-8 CSV та побудова Bachelor/Master
│   ├── analysis.py                 # Поліморфний аналіз над Sequence[Rateable] (без isinstance)
│   ├── reporting.py                # ManagedReportWriter, format_classic_report, format_report
│   └── cli.py                      # Інтерфейс командного рядка (коди 0, 2, 3)
├── tests/
│   ├── test_models.py              # 18 тест-кейсів: @property, setter-и, dunder, dataclass, Protocol
│   ├── test_loader.py              # 16 тест-кейсів: валідний/порожній/пошкоджений CSV
│   ├── test_analysis.py            # 3 тест-кейси: обидва підтипи, duck typing, порожній вхід
│   └── test_reporting_cli.py       # 5 тест-кейсів: звірка з ЛР № 6, контекстний менеджер, CLI
├── pyproject.toml                  # Конфігурація пакета, scripts, pytest і ruff
├── README.md
└── REPORT.md
```

## Встановлення

### Середовище розробки (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

### Середовище розробки (macOS / Linux)

```bash
python3 -m venv .venv
./.venv/bin/python -m pip install -e ".[dev]"
```

## Запуск тестів, перевірки стилю та збірки `wheel`

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\ruff.exe check
.\.venv\Scripts\ruff.exe format --check
.\.venv\Scripts\python.exe -m build --wheel
```

*(У macOS / Linux заміни `.\.venv\Scripts\` на `./.venv/bin/`.)*

### Встановлення `wheel` у чисте середовище

```powershell
python -m venv .venv-wheel
.\.venv-wheel\Scripts\python.exe -m pip install --no-deps .\dist\kzp_oop_report-0.2.0-py3-none-any.whl
```

## Використання CLI

```powershell
# Успішний запуск через модуль (код завершення 0)
.\.venv-wheel\Scripts\python.exe -m kzp_lab07.cli data\input.csv reports\oop-summary.txt

# Успішний запуск через консольний скрипт із власним порогом (код 0)
.\.venv-wheel\Scripts\kzp-oop-report.exe data\input.csv reports\oop-summary.txt --threshold 90

# Помилковий сценарій: відсутній або некоректний CSV (код завершення 2, файл звіту не створюється)
.\.venv-wheel\Scripts\kzp-oop-report.exe data\missing.csv reports\err.txt
```

**Коди завершення CLI:**
- `0` — звіт успішно сформовано та записано у UTF-8;
- `2` — помилка вхідних даних CSV або неприпустимий `--threshold` (поза `0.0..100.0`);
- `3` — помилка запису вихідного файла звіту (`OSError`).

## Приклад вихідного звіту (`data/input.csv`)

```text
=== Звіт: Реєстр студентів (Варіант № 6) ===
Поріг відбору (average >=): 90.00
Усього записів: 6
Відібрано (average >= 90.00): 3
Унікальні групи: КІ-201, КІ-301, КІ-502, КІ-506
Середній бал (усі): 84.50
Середній бал (відібрані): 90.67
Найкращий результат: Марія Коваль (КІ-502, бал 92.00)
Кількість студентів за групами (усі):
  КІ-201: 1
  КІ-301: 2
  КІ-502: 2
  КІ-506: 1
Кількість за групами (average >= 90.00):
  КІ-301: 1
  КІ-502: 2
Відібрані студенти (average >= 90.00):
  - Богдан Ткаченко
  - Марія Коваль
  - Софія Савченко
--- Рейтинг (об'єктна модель, ЛР № 7) ---
Найвищий рейтинг: Марія Коваль (КІ-502, рейтинг 99.50)
Рейтинг груп (середній поліморфний бал):
  КІ-502: 98.50
  КІ-506: 89.50
  КІ-301: 85.88
  КІ-201: 62.95
```