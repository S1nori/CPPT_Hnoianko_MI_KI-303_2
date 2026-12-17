"""Тести класів, @property, @dataclass, спеціальних методів і Protocol."""

import dataclasses

import pytest

from kzp_lab07.models import Bachelor, Learner, Master, Rateable, RegistrySummary


class FakeRateable:
    """Сторонній клас без спадкування від Learner для перевірки duck typing."""

    def __init__(self, full_name: str, group: str, average: float, custom_rating: float) -> None:
        self._full_name = full_name
        self._group = group
        self._average = average
        self._custom_rating = custom_rating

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
        return self._custom_rating


def test_properties_and_normalization() -> None:
    bachelor = Bachelor("  Петренко, Іван  ", " кі-301 ", 3, 87.5)
    assert bachelor.full_name == "Петренко, Іван"
    assert bachelor.group == "КІ-301"
    assert bachelor.year == 3
    assert bachelor.average == 87.5
    bachelor.average = 0.0
    assert bachelor.average == 0.0
    bachelor.average = 100.0
    assert bachelor.average == 100.0


@pytest.mark.parametrize("bad_avg", [-0.01, 100.01, float("nan"), float("inf"), True, "90"])
def test_average_setter_rejects_invalid_values(bad_avg: object) -> None:
    bachelor = Bachelor("Петренко, Іван", "КІ-301", 3, 87.5)
    with pytest.raises(ValueError):
        bachelor.average = bad_avg  # type: ignore[assignment]


@pytest.mark.parametrize(
    ("cls", "bad_year"),
    [
        (Bachelor, 0),
        (Bachelor, 5),
        (Bachelor, True),
        (Master, 4),
        (Master, 7),
        (Master, "5"),
    ],
)
def test_year_setter_validates_subtype_bounds(cls: type[Learner], bad_year: object) -> None:
    valid_year = 3 if cls is Bachelor else 5
    student = cls("Тест Студент", "КІ-301", valid_year, 85.0)
    with pytest.raises(ValueError):
        student.year = bad_year  # type: ignore[assignment]


def test_subtypes_have_different_rating_formulas() -> None:
    bachelor = Bachelor("Іван Петренко", "КІ-301", 3, 90.0)
    master = Master("Софія Савченко", "КІ-502", 5, 90.0)
    assert bachelor.rating() == 87.0
    assert master.rating() == 97.5
    assert bachelor.rating() != master.rating()


def test_base_learner_rating_not_implemented() -> None:
    base = Learner("Базовий", "КІ-101", 1, 80.0)
    with pytest.raises(NotImplementedError):
        base.rating()


def test_str_repr_eq_and_lt() -> None:
    first = Bachelor("Богдан Ткаченко", "КІ-301", 3, 90.0)
    duplicate = Bachelor("Богдан Ткаченко", "кі-301", 3, 90.0)
    other = Bachelor("Олег Шевченко", "КІ-201", 2, 65.5)
    master = Master("Богдан Ткаченко", "КІ-301", 5, 90.0)

    assert "Богдан Ткаченко" in str(first)
    assert "90.00" in str(first)
    assert repr(first) == (
        "Bachelor(full_name='Богдан Ткаченко', group='КІ-301', year=3, average=90.0)"
    )
    assert first == duplicate
    assert first != other
    assert first != master
    assert first.__eq__("не студент") is NotImplemented
    assert first != "не студент"
    assert other < first
    assert first.__lt__(42) is NotImplemented


def test_registry_summary_is_immutable() -> None:
    student = Master("Марія Коваль", "КІ-502", 5, 92.0)
    summary = RegistrySummary(
        threshold=90.0,
        total_count=1,
        selected_count=1,
        groups=("КІ-502",),
        overall_average=92.0,
        selected_average=92.0,
        best_student=student,
        top_rated=student,
        group_counts=(("КІ-502", 1),),
        selected_group_counts=(("КІ-502", 1),),
        group_ratings=(("КІ-502", 99.5),),
        selected_names=("Марія Коваль",),
    )
    with pytest.raises(dataclasses.FrozenInstanceError):
        summary.total_count = 2  # type: ignore[misc]


def test_protocol_accepts_duck_typed_object() -> None:
    item: Rateable = FakeRateable("Аліса", "КІ-999", 95.0, 111.0)
    assert item.full_name == "Аліса"
    assert item.group == "КІ-999"
    assert item.average == 95.0
    assert item.rating() == 111.0
