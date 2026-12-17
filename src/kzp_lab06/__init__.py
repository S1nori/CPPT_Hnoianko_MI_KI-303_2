"""Пакет обробки та аналізу реєстру студентів (ЛР № 6, варіант № 6)."""

from .analysis import (
    DEFAULT_THRESHOLD,
    average_score,
    best_student,
    count_by_group,
    filter_top_students,
    make_summary,
    summarize,
    unique_groups,
)
from .errors import DataError
from .loader import load_records
from .reporting import format_report, write_report

__all__ = [
    "DEFAULT_THRESHOLD",
    "DataError",
    "average_score",
    "best_student",
    "count_by_group",
    "filter_top_students",
    "format_report",
    "load_records",
    "make_summary",
    "summarize",
    "unique_groups",
    "write_report",
]
