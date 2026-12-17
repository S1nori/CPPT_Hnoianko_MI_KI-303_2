"""Тести форматування, запису UTF-8 звіту та CLI."""

from pathlib import Path

import pytest

from kzp_lab06.analysis import make_summary
from kzp_lab06.cli import main
from kzp_lab06.reporting import format_report, write_report

SAMPLE_RECORDS: list[dict[str, object]] = [
    {"full_name": "Петренко, Іван", "group": "КІ-301", "year": 3, "average": 87.5},
    {"full_name": "Марія Коваль", "group": "КІ-502", "year": 5, "average": 92.0},
    {"full_name": "Богдан Ткаченко", "group": "КІ-301", "year": 3, "average": 90.0},
]


def test_format_report_is_deterministic() -> None:
    """Перевіряє, що порядок вхідних записів не змінює текст звіту."""
    first = format_report(make_summary(SAMPLE_RECORDS))
    second = format_report(make_summary(list(reversed(SAMPLE_RECORDS))))
    assert first == second


def test_write_report_creates_nested_directory_and_utf8_file(tmp_path: Path) -> None:
    """Перевіряє створення вкладених каталогів і запис UTF-8 через with."""
    output = tmp_path / "nested" / "dir" / "report.txt"
    write_report(output, "Готово\n")
    assert output.read_text(encoding="utf-8") == "Готово\n"


def test_cli_success_creates_expected_report(tmp_path: Path) -> None:
    """Перевіряє успішний запуск CLI (код 0) та вміст сформованого звіту."""
    csv_path = tmp_path / "input.csv"
    csv_path.write_text(
        "full_name,group,year,average\n"
        '"Петренко, Іван",КІ-301,3,87.5\n'
        "Марія Коваль,КІ-502,5,92.0\n"
        "Богдан Ткаченко,КІ-301,3,90.0\n",
        encoding="utf-8",
    )
    output = tmp_path / "reports" / "summary.txt"

    exit_code = main([str(csv_path), str(output)])

    assert exit_code == 0
    text = output.read_text(encoding="utf-8")
    assert "Усього записів: 3" in text
    assert "Відібрано (average >= 90.00): 2" in text
    assert "Найкращий результат: Марія Коваль (КІ-502, бал 92.00)" in text


def test_cli_empty_filter_writes_explicit_message(tmp_path: Path) -> None:
    """Перевіряє коректну обробку порожнього результату відбору через --threshold."""
    csv_path = tmp_path / "input.csv"
    csv_path.write_text(
        "full_name,group,year,average\nІван,КІ-301,3,80.0\n",
        encoding="utf-8",
    )
    output = tmp_path / "summary.txt"

    exit_code = main([str(csv_path), str(output), "--threshold", "95"])

    assert exit_code == 0
    assert "відбір повернув порожній результат" in output.read_text(encoding="utf-8")


def test_cli_broken_csv_returns_nonzero_and_writes_stderr(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Перевіряє ненульовий код 2 і повідомлення в stderr для пошкодженого CSV."""
    csv_path = tmp_path / "broken.csv"
    csv_path.write_text(
        "full_name,group,year,average\nІван,КІ-301,3,not_a_number\n",
        encoding="utf-8",
    )
    output = tmp_path / "should_not_exist.txt"

    exit_code = main([str(csv_path), str(output)])

    captured = capsys.readouterr()
    assert exit_code == 2
    assert not output.exists()
    assert "Помилка даних" in captured.err
    assert "Рядок 2" in captured.err


def test_cli_invalid_threshold_returns_nonzero(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Перевіряє відхилення некоректного порога --threshold."""
    csv_path = tmp_path / "input.csv"
    csv_path.write_text("full_name,group,year,average\n", encoding="utf-8")
    output = tmp_path / "summary.txt"

    exit_code = main([str(csv_path), str(output), "--threshold", "150"])

    captured = capsys.readouterr()
    assert exit_code == 2
    assert "--threshold" in captured.err
