"""Чисті функції аналізу та агрегування записів студентів (варіант № 6)."""

from collections.abc import Iterable

DEFAULT_THRESHOLD = 90.0
NUMERIC_METRICS = {"average", "year"}


def filter_top_students(
    records: Iterable[dict[str, object]],
    min_average: float = DEFAULT_THRESHOLD,
) -> list[dict[str, object]]:
    """Відбирає студентів, чий середній бал не менший за заданий поріг."""
    return [record for record in records if float(record["average"]) >= min_average]


def unique_groups(records: Iterable[dict[str, object]]) -> set[str]:
    """Повертає множину унікальних академічних груп."""
    return {str(record["group"]) for record in records}


def count_by_group(records: list[dict[str, object]]) -> dict[str, int]:
    """Обчислює кількість студентів у кожній групі в детермінованому порядку."""
    groups = unique_groups(records)
    return {
        group: sum(1 for record in records if str(record["group"]) == group)
        for group in sorted(groups)
    }


def average_score(records: list[dict[str, object]]) -> float | None:
    """Обчислює середній бал по вибірці або повертає None для порожнього списку."""
    if not records:
        return None
    return sum(float(record["average"]) for record in records) / len(records)


def best_student(records: list[dict[str, object]]) -> dict[str, object] | None:
    """Повертає запис із найвищим середнім балом (стабільно за ПІБ при рівності)."""
    if not records:
        return None
    return max(
        records,
        key=lambda record: (float(record["average"]), str(record["full_name"])),
    )


def summarize(
    records: list[dict[str, object]],
    *metrics: str,
    min_average: float = DEFAULT_THRESHOLD,
    **labels: str,
) -> dict[str, object]:
    """Обчислює суми вказаних метрик для відібраних студентів.

    Демонструє типовий параметр, *args та **kwargs.
    """
    unknown_labels = set(labels) - set(metrics)
    if unknown_labels:
        raise ValueError(f"Мітки не відповідають метрикам: {', '.join(sorted(unknown_labels))}")

    for metric in metrics:
        if metric not in NUMERIC_METRICS:
            raise ValueError(f"Невідома метрика: {metric}")

    selected = filter_top_students(records, min_average=min_average)
    result: dict[str, object] = {"count": len(selected)}
    for metric in metrics:
        key = labels.get(metric, metric)
        result[key] = sum((float(record[metric]) for record in selected), 0.0)
    return result


def make_summary(
    records: list[dict[str, object]],
    min_average: float = DEFAULT_THRESHOLD,
) -> dict[str, object]:
    """Формує повний словник аналітики варіанта № 6 для генерації звіту."""
    selected = filter_top_students(records, min_average=min_average)
    return {
        "threshold": min_average,
        "total_count": len(records),
        "selected_count": len(selected),
        "all_groups": sorted(unique_groups(records)),
        "selected_groups": sorted(unique_groups(selected)),
        "counts_all": count_by_group(records),
        "counts_selected": count_by_group(selected),
        "overall_average": average_score(records),
        "selected_average": average_score(selected),
        "best_student": best_student(records),
        "selected_names": sorted(str(record["full_name"]) for record in selected),
    }
