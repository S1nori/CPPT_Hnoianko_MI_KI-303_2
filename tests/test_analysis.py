"""Тести поліморфного аналізу та duck typing без перевірки конкретного підтипу."""

from kzp_lab07.analysis import (
    average_score,
    best_student,
    count_by_group,
    filter_top_learners,
    make_summary,
    rating_by_group,
    top_rated_learner,
    unique_groups,
)
from kzp_lab07.models import Bachelor, Master


class CustomCandidate:
    """Об'єкт іншого класу для перевірки аналізу через протокол Rateable."""

    def __init__(self, full_name: str, group: str, average: float, score: float) -> None:
        self._full_name = full_name
        self._group = group
        self._average = average
        self._score = score

    @property
    def full_name(self) -> str:
        return self._full_name

    @property
    def group(self) -> str:
        return self._group

    @property
    def average(self) -> float:
        return self._average

    def rating(self) -> float:
        return self._score


def test_analysis_with_both_subtypes() -> None:
    learners = [
        Bachelor("Петренко, Іван", "КІ-301", 3, 87.5),
        Master("Марія Коваль", "КІ-502", 5, 92.0),
        Bachelor("Богдан Ткаченко", "КІ-301", 3, 90.0),
        Master("Софія Савченко", "КІ-502", 5, 90.0),
    ]
    selected = filter_top_learners(learners, min_average=90.0)
    assert len(selected) == 3
    assert unique_groups(learners) == {"КІ-301", "КІ-502"}
    assert count_by_group(learners) == {"КІ-301": 2, "КІ-502": 2}
    assert average_score(selected) == (92.0 + 90.0 + 90.0) / 3
    assert best_student(learners) == learners[1]
    assert top_rated_learner(learners) == learners[1]
    assert rating_by_group(learners) == {"КІ-502": 98.5, "КІ-301": 85.88}


def test_analysis_supports_duck_typed_objects() -> None:
    candidates = [
        CustomCandidate("Олена", "Т-1", 88.0, 91.0),
        CustomCandidate("Дмитро", "Т-2", 95.0, 89.0),
    ]
    assert best_student(candidates) is candidates[1]
    assert top_rated_learner(candidates) is candidates[0]
    assert rating_by_group(candidates) == {"Т-1": 91.0, "Т-2": 89.0}


def test_analysis_handles_empty_input() -> None:
    assert filter_top_learners([]) == []
    assert unique_groups([]) == set()
    assert count_by_group([]) == {}
    assert average_score([]) is None
    assert best_student([]) is None
    assert top_rated_learner([]) is None
    assert rating_by_group([]) == {}
    summary = make_summary([])
    assert summary.total_count == 0
    assert summary.group_ratings == ()
