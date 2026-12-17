"""Публічний API пакета kzp_lab07."""

from kzp_lab07.analysis import (
    DEFAULT_THRESHOLD,
    average_score,
    best_student,
    count_by_group,
    filter_top_learners,
    make_summary,
    rating_by_group,
    top_rated_learner,
    unique_groups,
)
from kzp_lab07.errors import DataError
from kzp_lab07.loader import load_learners
from kzp_lab07.models import Bachelor, Learner, Master, Rateable, RegistrySummary
from kzp_lab07.reporting import (
    ManagedReportWriter,
    format_classic_report,
    format_report,
    write_report,
)

__all__ = [
    "Bachelor",
    "DEFAULT_THRESHOLD",
    "DataError",
    "Learner",
    "ManagedReportWriter",
    "Master",
    "Rateable",
    "RegistrySummary",
    "average_score",
    "best_student",
    "count_by_group",
    "filter_top_learners",
    "format_classic_report",
    "format_report",
    "load_learners",
    "make_summary",
    "rating_by_group",
    "top_rated_learner",
    "unique_groups",
    "write_report",
]
