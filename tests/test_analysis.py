"""Тести функцій аналізу записів студентів (варіант № 6)."""

import pytest

from kzp_lab06.analysis import (
    average_score,
    best_student,
    count_by_group,
    filter_top_students,
    make_summary,
    summarize,
    unique_groups,
)

SAMPLE_RECORDS: list[dict[str, object]] = [
    {"full_name": "Петренко, Іван", "group": "КІ-301", "year": 3, "average": 87.5},
    {"full_name": "Марія Коваль", "group": "КІ-502", "year": 5, "average": 92.0},
    {"full_name": "Богдан Ткаченко", "group": "КІ-301", "year": 3, "average": 90.0},
    {"full_name": "Софія Савченко", "group": "КІ-502", "year": 5, "average": 90.0},
    {"full_name": "Анастасія Бондар", "group": "КІ-506", "year": 5, "average": 82.0},
    {"full_name": "Олег Шевченко", "group": "КІ-201", "year": 2, "average": 65.5},
]


def test_filter_includes_boundary_value_90() -> None:
    """Перевіряє, що граничний бал 90.0 потрапляє у відбір (>= 90)."""
    selected = filter_top_students(SAMPLE_RECORDS)
    assert len(selected) == 3
    assert {str(r["full_name"]) for r in selected} == {
        "Марія Коваль",
        "Богдан Ткаченко",
        "Софія Савченко",
    }


def test_duplicates_handled_by_set_and_count_dict() -> None:
    """Перевіряє унікальність множини груп та коректність лічильників дублікатів."""
    assert unique_groups(SAMPLE_RECORDS) == {"КІ-201", "КІ-301", "КІ-502", "КІ-506"}
    assert count_by_group(SAMPLE_RECORDS) == {
        "КІ-201": 1,
        "КІ-301": 2,
        "КІ-502": 2,
        "КІ-506": 1,
    }


def test_empty_records_and_empty_filter_result() -> None:
    """Перевіряє порожній вхід і порожній результат відбору."""
    assert average_score([]) is None
    assert best_student([]) is None
    assert count_by_group([]) == {}

    empty_summary = make_summary([])
    assert empty_summary["total_count"] == 0
    assert empty_summary["selected_count"] == 0
    assert empty_summary["all_groups"] == []
    assert empty_summary["best_student"] is None

    no_match = make_summary(SAMPLE_RECORDS, min_average=99.0)
    assert no_match["total_count"] == 6
    assert no_match["selected_count"] == 0
    assert no_match["selected_average"] is None
    assert no_match["counts_selected"] == {}


def test_best_student_and_average_score() -> None:
    """Перевіряє середній бал і вибір найкращого студента."""
    assert average_score(SAMPLE_RECORDS) == pytest.approx(84.5)
    best = best_student(SAMPLE_RECORDS)
    assert best is not None
    assert best["full_name"] == "Марія Коваль"
    assert best["average"] == 92.0


def test_summarize_args_defaults_kwargs_and_empty_selection() -> None:
    """Перевіряє типовий параметр, *args, **kwargs та повернення 0.0 для порожнього відбору."""
    result = summarize(
        SAMPLE_RECORDS,
        "average",
        "year",
        average="Сума балів",
        year="Сума курсів",
    )
    assert result == {"count": 3, "Сума балів": 272.0, "Сума курсів": 13.0}

    empty_sel = summarize(SAMPLE_RECORDS, "average", min_average=99.0, average="Сума балів")
    assert empty_sel == {"count": 0, "Сума балів": 0.0}
    assert type(empty_sel["Сума балів"]) is float


def test_summarize_rejects_unknown_metric_or_label() -> None:
    """Перевіряє явну помилку ValueError для невідомої метрики або мітки."""
    with pytest.raises(ValueError, match="Невідома метрика"):
        summarize(SAMPLE_RECORDS, "unknown")

    with pytest.raises(ValueError, match="Мітки не відповідають метрикам"):
        summarize(SAMPLE_RECORDS, "average", unknown="Назва")
