"""Тести завантаження, перетворення типів та валідації CSV."""

from pathlib import Path

import pytest

from kzp_lab06.errors import DataError
from kzp_lab06.loader import load_records

HEADER = "full_name,group,year,average\n"


def test_load_valid_csv_with_comma_and_normalization(tmp_path: Path) -> None:
    """Перевіряє коректне читання лапок із комою, нормалізацію групи та типи полів."""
    csv_path = tmp_path / "students.csv"
    csv_path.write_text(
        HEADER + '"Петренко, Іван",кі-301,3,87.5\nМарія Коваль,КІ-502,5,92.0\n',
        encoding="utf-8",
    )

    records = load_records(csv_path)

    assert len(records) == 2
    assert records[0] == {
        "full_name": "Петренко, Іван",
        "group": "КІ-301",
        "year": 3,
        "average": 87.5,
    }
    assert type(records[0]["year"]) is int
    assert type(records[0]["average"]) is float


def test_load_empty_csv_with_header_returns_empty_list(tmp_path: Path) -> None:
    """Перевіряє, що CSV лише із заголовком повертає порожній список."""
    csv_path = tmp_path / "empty_rows.csv"
    csv_path.write_text(HEADER, encoding="utf-8")

    assert load_records(csv_path) == []


def test_load_completely_empty_file_raises_data_error(tmp_path: Path) -> None:
    """Перевіряє відхилення файла без заголовка CSV."""
    csv_path = tmp_path / "empty.csv"
    csv_path.write_text("", encoding="utf-8")

    with pytest.raises(DataError, match="порожній"):
        load_records(csv_path)


def test_load_missing_column_raises_data_error(tmp_path: Path) -> None:
    """Перевіряє помилку при відсутності обов'язкового стовпця в заголовку."""
    csv_path = tmp_path / "missing_col.csv"
    csv_path.write_text("full_name,group,year\nІван,КІ-301,3\n", encoding="utf-8")

    with pytest.raises(DataError, match="Некоректний заголовок CSV"):
        load_records(csv_path)


def test_load_missing_value_in_row_raises_data_error(tmp_path: Path) -> None:
    """Перевіряє помилку для неповного рядка та порожнього значення поля."""
    short_row = tmp_path / "short.csv"
    short_row.write_text(HEADER + "Іван,КІ-301,3\n", encoding="utf-8")
    with pytest.raises(DataError, match="Рядок 2.*average"):
        load_records(short_row)

    blank_value = tmp_path / "blank.csv"
    blank_value.write_text(HEADER + "Іван,   ,3,85.0\n", encoding="utf-8")
    with pytest.raises(DataError, match="Рядок 2.*group"):
        load_records(blank_value)


def test_load_extra_column_in_row_raises_data_error(tmp_path: Path) -> None:
    """Перевіряє помилку при наявності зайвого значення в рядку."""
    csv_path = tmp_path / "extra.csv"
    csv_path.write_text(HEADER + "Іван,КІ-301,3,85.0,extra\n", encoding="utf-8")

    with pytest.raises(DataError, match="Рядок 2.*зайві"):
        load_records(csv_path)


@pytest.mark.parametrize("bad_avg", ["abc", "-5.0", "105.0", "nan", "inf"])
def test_load_invalid_average_raises_data_error(tmp_path: Path, bad_avg: str) -> None:
    """Перевіряє відхилення нечислових, від'ємних, >100 та нескінченних балів."""
    csv_path = tmp_path / "bad_avg.csv"
    csv_path.write_text(HEADER + f"Іван,КІ-301,3,{bad_avg}\n", encoding="utf-8")

    with pytest.raises(DataError, match="Рядок 2.*average") as exc_info:
        load_records(csv_path)

    if bad_avg == "abc":
        assert isinstance(exc_info.value.__cause__, ValueError)


@pytest.mark.parametrize("bad_year", ["три", "0", "7"])
def test_load_invalid_year_raises_data_error(tmp_path: Path, bad_year: str) -> None:
    """Перевіряє відхилення некоректного номера курсу."""
    csv_path = tmp_path / "bad_year.csv"
    csv_path.write_text(HEADER + f"Іван,КІ-301,{bad_year},85.0\n", encoding="utf-8")

    with pytest.raises(DataError, match="Рядок 2.*year"):
        load_records(csv_path)


def test_load_missing_file_preserves_os_error_cause(tmp_path: Path) -> None:
    """Перевіряє збереження OSError у __cause__ для відсутнього файла."""
    missing = tmp_path / "no_such_file.csv"

    with pytest.raises(DataError, match="Не вдалося прочитати") as exc_info:
        load_records(missing)

    assert isinstance(exc_info.value.__cause__, OSError)
