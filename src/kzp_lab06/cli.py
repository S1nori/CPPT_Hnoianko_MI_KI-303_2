"""Інтерфейс командного рядка для обробки реєстру студентів."""

import argparse
import math
import sys
from pathlib import Path

from .analysis import DEFAULT_THRESHOLD, make_summary
from .errors import DataError
from .loader import load_records
from .reporting import format_report, write_report


def _print_error(message: str) -> None:
    """Виводить повідомлення про помилку в stderr із явним кодуванням UTF-8."""
    try:
        sys.stderr.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    print(message, file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    """Точка входу CLI: читає CSV, виконує аналіз і записує текстовий звіт."""
    parser = argparse.ArgumentParser(
        prog="kzp-lab06",
        description="Аналіз реєстру студентів (варіант № 6) із CSV у текстовий звіт.",
    )
    parser.add_argument("input_csv", type=Path, help="Шлях до вхідного UTF-8 CSV-файла")
    parser.add_argument("output_report", type=Path, help="Шлях до вихідного файла звіту")
    parser.add_argument(
        "--threshold",
        type=float,
        default=DEFAULT_THRESHOLD,
        help=f"Поріг відбору середнього бала (за замовчуванням: {DEFAULT_THRESHOLD})",
    )
    args = parser.parse_args(argv)

    if not math.isfinite(args.threshold) or args.threshold < 0.0 or args.threshold > 100.0:
        _print_error("Помилка даних: поріг --threshold має бути числом у межах 0.0..100.0")
        return 2

    try:
        records = load_records(args.input_csv)
        summary = make_summary(records, min_average=args.threshold)
        write_report(args.output_report, format_report(summary))
    except DataError as error:
        _print_error(f"Помилка даних: {error}")
        return 2
    except OSError as error:
        _print_error(f"Помилка запису звіту: {error}")
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
