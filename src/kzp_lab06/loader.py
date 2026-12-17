"""Завантаження, перетворення типів і валідація CSV-файла реєстру студентів."""

import csv
import math
from pathlib import Path

from .errors import DataError

REQUIRED_FIELDS = ("full_name", "group", "year", "average")


def load_records(path: Path) -> list[dict[str, object]]:
    """Читає UTF-8 CSV-файл і повертає список типізованих записів студентів."""
    try:
        with path.open("r", encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source)
            if reader.fieldnames is None:
                raise DataError(f"Файл {path} порожній або не містить заголовка CSV")

            actual_fields = [field.strip() for field in reader.fieldnames]
            missing = [field for field in REQUIRED_FIELDS if field not in actual_fields]
            if missing or len(actual_fields) != len(REQUIRED_FIELDS):
                raise DataError(
                    "Некоректний заголовок CSV. "
                    f"Очікується: {', '.join(REQUIRED_FIELDS)}; "
                    f"отримано: {', '.join(actual_fields)}"
                )

            records: list[dict[str, object]] = []
            for row_number, row in enumerate(reader, start=2):
                records.append(_parse_row(row, row_number))
            return records
    except OSError as error:
        raise DataError(f"Не вдалося прочитати файл: {path}") from error


def _parse_row(row: dict[str | None, str | None], row_number: int) -> dict[str, object]:
    """Перетворює один рядок DictReader на типізований словник студента."""
    if None in row:
        raise DataError(f"Рядок {row_number}: виявлено зайві поля поза заголовком CSV")

    full_name = _require_text(row, "full_name", row_number)
    group = _require_text(row, "group", row_number).upper()
    year = _parse_year(row, row_number)
    average = _parse_average(row, row_number)

    return {
        "full_name": full_name,
        "group": group,
        "year": year,
        "average": average,
    }


def _require_text(row: dict[str | None, str | None], field: str, row_number: int) -> str:
    """Повертає нормалізований непорожній рядок поля або кидає DataError."""
    raw = row.get(field)
    if raw is None:
        raise DataError(f"Рядок {row_number}: відсутнє значення поля {field}")
    value = raw.strip()
    if not value:
        raise DataError(f"Рядок {row_number}: поле {field} не може бути порожнім")
    return value


def _parse_year(row: dict[str | None, str | None], row_number: int) -> int:
    """Перетворює курс студента на ціле число в діапазоні 1..6."""
    raw = _require_text(row, "year", row_number)
    try:
        year = int(raw)
    except ValueError as error:
        raise DataError(f"Рядок {row_number}: поле year має бути цілим числом") from error
    if not 1 <= year <= 6:
        raise DataError(f"Рядок {row_number}: поле year має бути в межах 1..6")
    return year


def _parse_average(row: dict[str | None, str | None], row_number: int) -> float:
    """Перетворює середній бал на скінченне число в діапазоні 0.0..100.0."""
    raw = _require_text(row, "average", row_number)
    try:
        average = float(raw)
    except ValueError as error:
        raise DataError(f"Рядок {row_number}: поле average має бути числом") from error
    if not math.isfinite(average):
        raise DataError(f"Рядок {row_number}: поле average має бути скінченним числом")
    if average < 0.0 or average > 100.0:
        raise DataError(f"Рядок {row_number}: поле average має бути в межах 0.0..100.0")
    return average
