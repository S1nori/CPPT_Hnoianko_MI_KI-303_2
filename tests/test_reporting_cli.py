"""Тести сумісності звіту, контекстного менеджера та CLI."""

from pathlib import Path

import pytest

from kzp_lab07.analysis import make_summary
from kzp_lab07.cli import main
from kzp_lab07.loader import load_learners
from kzp_lab07.reporting import (
    ManagedReportWriter,
    format_classic_report,
    format_report,
)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def test_classic_report_matches_lab06_baseline() -> None:
    learners = load_learners(DATA_DIR / "input.csv")
    summary = make_summary(learners, min_average=90.0)
    baseline = (DATA_DIR / "lab06_baseline_summary.txt").read_text(encoding="utf-8")
    assert format_classic_report(summary) == baseline
    full_report = format_report(summary)
    assert full_report.startswith(baseline.rstrip("\n"))


def test_format_report_is_deterministic_on_reversed_input() -> None:
    learners = load_learners(DATA_DIR / "input.csv")
    normal = format_report(make_summary(learners))
    reversed_text = format_report(make_summary(list(reversed(learners))))
    assert normal == reversed_text


def test_managed_report_writer_closes_on_exception(tmp_path: Path) -> None:
    target = tmp_path / "nested" / "out.txt"
    writer = ManagedReportWriter(target)
    with pytest.raises(RuntimeError, match="boom"):
        with writer as file:
            file.write("partial")
            raise RuntimeError("boom")
    assert writer.closed is True
    assert target.exists()


def test_cli_success_and_empty_selection(tmp_path: Path) -> None:
    out_file = tmp_path / "reports" / "summary.txt"
    code = main([str(DATA_DIR / "input.csv"), str(out_file)])
    assert code == 0
    content = out_file.read_text(encoding="utf-8")
    assert "Усього записів: 6" in content
    assert "Рейтинг груп (середній поліморфний бал):" in content

    empty_out = tmp_path / "empty.txt"
    assert main([str(DATA_DIR / "input.csv"), str(empty_out), "--threshold", "95"]) == 0
    assert "відбір повернув порожній результат" in empty_out.read_text(encoding="utf-8")


def test_cli_errors_return_nonzero(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    broken = tmp_path / "broken.csv"
    broken.write_text("full_name,group,year,average\nІван,КІ-301,3,abc\n", encoding="utf-8")
    out = tmp_path / "err.txt"

    assert main([str(broken), str(out)]) == 2
    assert "Рядок 2" in capsys.readouterr().err
    assert not out.exists()

    assert main([str(DATA_DIR / "input.csv"), str(out), "--threshold", "150"]) == 2
    assert "--threshold" in capsys.readouterr().err
