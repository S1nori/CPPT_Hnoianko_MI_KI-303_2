"""Командний інтерфейс пакета kzp_lab07."""

import argparse
import math
import sys
from collections.abc import Sequence

from kzp_lab07.analysis import DEFAULT_THRESHOLD, make_summary
from kzp_lab07.errors import DataError
from kzp_lab07.loader import load_learners
from kzp_lab07.reporting import format_report, write_report


def _build_parser() -> argparse.ArgumentParser:
    """Створює парсер аргументів CLI."""
    parser = argparse.ArgumentParser(
        prog="kzp-oop-report",
        description="Об'єктно-орієнтована обробка реєстру студентів (варіант № 6).",
    )
    parser.add_argument("input_csv", help="Шлях до вхідного UTF-8 CSV-файла.")
    parser.add_argument("output_report", help="Шлях до вихідного текстового звіту.")
    parser.add_argument(
        "--threshold",
        type=float,
        default=DEFAULT_THRESHOLD,
        help="Поріг відбору за середнім балом (0.0..100.0, типово 90.0).",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Точка входу CLI; повертає код завершення процесу."""
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")

    args = _build_parser().parse_args(argv)
    if not math.isfinite(args.threshold) or not 0.0 <= args.threshold <= 100.0:
        print(
            "Помилка даних: поріг --threshold має бути числом у межах 0.0..100.0",
            file=sys.stderr,
        )
        return 2

    try:
        learners = load_learners(args.input_csv)
    except DataError as error:
        print(f"Помилка даних: {error}", file=sys.stderr)
        return 2

    summary = make_summary(learners, min_average=args.threshold)
    report_text = format_report(summary)

    try:
        write_report(report_text, args.output_report)
    except OSError as error:
        print(f"Помилка запису звіту: {error}", file=sys.stderr)
        return 3

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
