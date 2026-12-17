"""Тести завантаження CSV та перетворення рядків на Bachelor/Master."""

from pathlib import Path

import pytest

from kzp_lab07.errors import DataError
from kzp_lab07.loader import load_learners
from kzp_lab07.models import Bachelor, Master


def test_load_valid_csv_creates_subtypes(tmp_path: Path) -> None:
    csv_file = tmp_path / "students.csv"
    csv_file.write_text(
        "full_name,group,year,average\n"
        '"Петренко, Іван",кі-301,3,87.5\n'
        "Марія Коваль,КІ-502,5,92.0\n"
        "Марія Коваль,КІ-502,5,92.0\n",
        encoding="utf-8",
    )
    learners = load_learners(csv_file)
    assert len(learners) == 3
    assert isinstance(learners[0], Bachelor)
    assert isinstance(learners[1], Master)
    assert learners[0].group == "КІ-301"
    assert learners[1] == learners[2]


def test_load_header_only_returns_empty_list(tmp_path: Path) -> None:
    csv_file = tmp_path / "empty_rows.csv"
    csv_file.write_text("full_name,group,year,average\n", encoding="utf-8")
    assert load_learners(csv_file) == []


def test_load_empty_file_raises_data_error(tmp_path: Path) -> None:
    csv_file = tmp_path / "empty.csv"
    csv_file.write_text("", encoding="utf-8")
    with pytest.raises(DataError, match="порожній"):
        load_learners(csv_file)


def test_load_missing_file_preserves_os_error_cause(tmp_path: Path) -> None:
    with pytest.raises(DataError) as exc_info:
        load_learners(tmp_path / "missing.csv")
    assert isinstance(exc_info.value.__cause__, OSError)


@pytest.mark.parametrize(
    ("content", "match"),
    [
        ("full_name,group,year\nІван,КІ-301,3\n", "відсутні"),
        ("full_name,group,year,average,extra\nІван,КІ-301,3,85,1\n", "зайві"),
        ("full_name,group,year,average\nІван,КІ-301,3,85,extra\n", "Рядок 2"),
        ("full_name,group,year,average\nІван,КІ-301,три,85\n", "year"),
        ("full_name,group,year,average\nІван,КІ-301,0,85\n", "Рядок 2"),
        ("full_name,group,year,average\nІван,КІ-301,7,85\n", "Рядок 2"),
        ("full_name,group,year,average\nІван,КІ-301,3,abc\n", "average"),
        ("full_name,group,year,average\nІван,КІ-301,3,-1\n", "Рядок 2"),
        ("full_name,group,year,average\nІван,КІ-301,3,101\n", "Рядок 2"),
        ("full_name,group,year,average\nІван,КІ-301,3,nan\n", "Рядок 2"),
        ("full_name,group,year,average\nІван,КІ-301,3,inf\n", "Рядок 2"),
        ("full_name,group,year,average\n ,КІ-301,3,85\n", "full_name"),
    ],
)
def test_load_invalid_csv_raises_with_context(tmp_path: Path, content: str, match: str) -> None:
    csv_file = tmp_path / "bad.csv"
    csv_file.write_text(content, encoding="utf-8")
    with pytest.raises(DataError, match=match):
        load_learners(csv_file)
