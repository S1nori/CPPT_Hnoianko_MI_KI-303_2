"""Об'єктна модель предметної області «Реєстр студентів» (варіант № 6)."""

import math
from dataclasses import dataclass
from typing import Protocol


class Rateable(Protocol):
    """Протокол об'єктів із даними студента та поліморфним методом rating()."""

    @property
    def full_name(self) -> str:
        """Повертає повне ім'я студента."""

    @property
    def group(self) -> str:
        """Повертає нормалізований шифр групи."""

    @property
    def average(self) -> float:
        """Повертає середній бал у межах 0.0..100.0."""

    def rating(self) -> float:
        """Обчислює зважений рейтинг студента."""


class Learner:
    """Базова сутність студента з інкапсульованим станом та валідацією."""

    MIN_YEAR: int = 1
    MAX_YEAR: int = 6

    def __init__(self, full_name: str, group: str, year: int, average: float) -> None:
        """Створює екземпляр студента та перевіряє інваріанти всіх полів."""
        if not isinstance(full_name, str) or not full_name.strip():
            raise ValueError("Поле full_name не може бути порожнім")
        if not isinstance(group, str) or not group.strip():
            raise ValueError("Поле group не може бути порожнім")
        self._full_name = full_name.strip()
        self._group = group.strip().upper()
        self.year = year
        self.average = average

    @property
    def full_name(self) -> str:
        """Повертає повне ім'я студента."""
        return self._full_name

    @property
    def group(self) -> str:
        """Повертає шифр групи у верхньому регістрі."""
        return self._group

    @property
    def year(self) -> int:
        """Повертає курс навчання."""
        return self._year

    @year.setter
    def year(self, value: int) -> None:
        """Встановлює курс із перевіркою допустимого діапазону типу."""
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("Поле year має бути цілим числом")
        if not self.MIN_YEAR <= value <= self.MAX_YEAR:
            raise ValueError(
                f"Поле year для {type(self).__name__} має бути в межах "
                f"{self.MIN_YEAR}..{self.MAX_YEAR}"
            )
        self._year = value

    @property
    def average(self) -> float:
        """Повертає середній бал."""
        return self._average

    @average.setter
    def average(self, value: float) -> None:
        """Встановлює скінченний середній бал у межах 0.0..100.0."""
        if isinstance(value, bool) or not isinstance(value, int | float):
            raise ValueError("Поле average має бути числом")
        numeric = float(value)
        if not math.isfinite(numeric) or not 0.0 <= numeric <= 100.0:
            raise ValueError("Поле average має бути скінченним числом у межах 0.0..100.0")
        self._average = numeric

    def rating(self) -> float:
        """Оголошує поліморфну операцію обчислення рейтингу для підтипів."""
        raise NotImplementedError("Підтипи мають реалізувати метод rating()")

    def __str__(self) -> str:
        """Повертає стисле подання студента для користувача."""
        return f"{self.full_name} ({self.group}, {self.year} курс, бал {self.average:.2f})"

    def __repr__(self) -> str:
        """Повертає діагностичне подання екземпляра."""
        return (
            f"{type(self).__name__}(full_name={self.full_name!r}, group={self.group!r}, "
            f"year={self.year!r}, average={self.average!r})"
        )

    def __eq__(self, other: object) -> bool:
        """Порівнює студентів одного конкретного підтипу за повним станом."""
        if not isinstance(other, Learner):
            return NotImplemented
        return (
            type(self) is type(other)
            and self.full_name == other.full_name
            and self.group == other.group
            and self.year == other.year
            and self.average == other.average
        )

    def __lt__(self, other: object) -> bool:
        """Задає стабільне впорядкування за середнім балом та ПІБ."""
        if not isinstance(other, Learner):
            return NotImplemented
        return (self.average, self.full_name, self.group, self.year) < (
            other.average,
            other.full_name,
            other.group,
            other.year,
        )


class Bachelor(Learner):
    """Студент бакалаврату (1–4 курс)."""

    MIN_YEAR: int = 1
    MAX_YEAR: int = 4

    def rating(self) -> float:
        """Обчислює рейтинг бакалавра: 0.9 * average + 2.0 * year."""
        return round(self.average * 0.9 + self.year * 2.0, 2)


class Master(Learner):
    """Студент магістратури (5–6 курс)."""

    MIN_YEAR: int = 5
    MAX_YEAR: int = 6

    def rating(self) -> float:
        """Обчислює рейтинг магістра: 1.0 * average + 1.5 * year."""
        return round(self.average * 1.0 + self.year * 1.5, 2)


@dataclass(frozen=True)
class RegistrySummary:
    """Незмінний зведений результат аналізу реєстру студентів."""

    threshold: float
    total_count: int
    selected_count: int
    groups: tuple[str, ...]
    overall_average: float | None
    selected_average: float | None
    best_student: Rateable | None
    top_rated: Rateable | None
    group_counts: tuple[tuple[str, int], ...]
    selected_group_counts: tuple[tuple[str, int], ...]
    group_ratings: tuple[tuple[str, float], ...]
    selected_names: tuple[str, ...]
