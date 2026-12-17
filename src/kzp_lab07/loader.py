"""Читання UTF-8 CSV та побудова об'єктів Learner."""

import csv
from pathlib import Path

from kzp_lab07.errors import DataError
from kzp_lab07.models import Bachelor, Learner, Master

REQUIRED_COLUMNS = ("full_name", "group", "year", "average")


def _parse_row(row: dict[str | None, str | None], row_number: int) -> Learner:
    """Перетворює один CSV-рядок на екземпляр Bachelor або Master."""
    if None in row:
        raise DataError(f"Рядок {row_number}: виявлено зайві стовпці")

    cleaned: dict[str, str] = {}
    for col in REQUIRED_COLUMNS:
        raw = row.get(col)
        if raw is None or not raw.strip():
            raise DataError(f"Рядок {row_number}: поле {col} відсутнє або порожнє")
        cleaned[col] = raw.strip()

    try:
        year = int(cleaned["year"])
    except ValueError as error:
        raise DataError(f"Рядок {row_number}: поле year має бути цілим числом") from error

    try:
        average = float(cleaned["average"])
    except ValueError as error:
        raise DataError(f"Рядок {row_number}: поле average має бути числом") from error

    cls: type[Learner] = Bachelor if year <= Bachelor.MAX_YEAR else Master
    try:
        return cls(
            full_name=cleaned["full_name"],
            group=cleaned["group"],
            year=year,
            average=average,
        )
    except ValueError as error:
        raise DataError(f"Рядок {row_number}: {error}") from error


def load_learners(path: Path | str) -> list[Learner]:
    """Читає CSV-файл у UTF-8 без його зміни та повертає список об'єктів Learner."""
    csv_path = Path(path)
    try:
        with csv_path.open("r", encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            if not reader.fieldnames:
                raise DataError(f"Файл {csv_path} порожній або не містить заголовка CSV")

            header = [name.strip() for name in reader.fieldnames]
            missing = [col for col in REQUIRED_COLUMNS if col not in header]
            if missing:
                raise DataError(
                    f"У файлі {csv_path} відсутні обов'язкові стовпці: {', '.join(missing)}"
                )
            if len(header) != len(set(header)):
                raise DataError(f"У файлі {csv_path} виявлено дубльовані назви стовпців")
            extra = [col for col in header if col not in REQUIRED_COLUMNS]
            if extra:
                raise DataError(f"У файлі {csv_path} виявлено зайві стовпці: {', '.join(extra)}")

            reader.fieldnames = header
            return [_parse_row(row, row_number) for row_number, row in enumerate(reader, start=2)]
    except OSError as error:
        raise DataError(f"Не вдалося прочитати файл: {csv_path}") from error
