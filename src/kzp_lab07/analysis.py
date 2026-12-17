"""Чисті функції аналізу над об'єктами, що задовольняють протокол Rateable."""

from collections.abc import Sequence

from kzp_lab07.models import Rateable, RegistrySummary

DEFAULT_THRESHOLD = 90.0


def filter_top_learners(
    learners: Sequence[Rateable],
    min_average: float = DEFAULT_THRESHOLD,
) -> list[Rateable]:
    """Повертає об'єкти із середнім балом не нижче min_average."""
    return [item for item in learners if item.average >= min_average]


def unique_groups(learners: Sequence[Rateable]) -> set[str]:
    """Повертає множину унікальних шифрів груп."""
    return {item.group for item in learners}


def count_by_group(learners: Sequence[Rateable]) -> dict[str, int]:
    """Рахує кількість записів у кожній групі у відсортованому порядку ключів."""
    groups = sorted(unique_groups(learners))
    return {group: sum(1 for item in learners if item.group == group) for group in groups}


def average_score(learners: Sequence[Rateable]) -> float | None:
    """Обчислює середній бал вибірки або None для порожньої колекції."""
    if not learners:
        return None
    return sum(item.average for item in learners) / len(learners)


def best_student(learners: Sequence[Rateable]) -> Rateable | None:
    """Повертає запис із найвищим середнім балом (стабільно за іменем)."""
    return max(learners, key=lambda item: (item.average, item.full_name), default=None)


def top_rated_learner(learners: Sequence[Rateable]) -> Rateable | None:
    """Повертає об'єкт із найбільшим поліморфним rating() або None."""
    return max(learners, key=lambda item: (item.rating(), item.full_name), default=None)


def rating_by_group(learners: Sequence[Rateable]) -> dict[str, float]:
    """Обчислює середній поліморфний рейтинг по групах (спадання, потім назва)."""
    groups = unique_groups(learners)
    computed = {
        group: round(
            sum(item.rating() for item in learners if item.group == group)
            / sum(1 for item in learners if item.group == group),
            2,
        )
        for group in groups
    }
    return dict(sorted(computed.items(), key=lambda pair: (-pair[1], pair[0])))


def make_summary(
    learners: Sequence[Rateable],
    min_average: float = DEFAULT_THRESHOLD,
) -> RegistrySummary:
    """Формує незмінний RegistrySummary на основі колекції Rateable."""
    selected = filter_top_learners(learners, min_average=min_average)
    groups = tuple(sorted(unique_groups(learners)))
    return RegistrySummary(
        threshold=min_average,
        total_count=len(learners),
        selected_count=len(selected),
        groups=groups,
        overall_average=average_score(learners),
        selected_average=average_score(selected),
        best_student=best_student(learners),
        top_rated=top_rated_learner(learners),
        group_counts=tuple(count_by_group(learners).items()),
        selected_group_counts=tuple(count_by_group(selected).items()),
        group_ratings=tuple(rating_by_group(learners).items()),
        selected_names=tuple(sorted(item.full_name for item in selected)),
    )
