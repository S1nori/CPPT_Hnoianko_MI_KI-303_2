"""Форматування детермінованого текстового звіту та запис у UTF-8 файл."""

from pathlib import Path
from typing import cast


def format_report(summary: dict[str, object]) -> str:
    """Перетворює словник аналітики варіанта № 6 на стабільний текст звіту."""
    threshold = cast(float, summary["threshold"])
    total_count = cast(int, summary["total_count"])
    selected_count = cast(int, summary["selected_count"])
    all_groups = cast(list[str], summary["all_groups"])
    counts_all = cast(dict[str, int], summary["counts_all"])
    counts_selected = cast(dict[str, int], summary["counts_selected"])
    overall_avg = cast(float | None, summary["overall_average"])
    selected_avg = cast(float | None, summary["selected_average"])
    best = cast(dict[str, object] | None, summary["best_student"])
    selected_names = cast(list[str], summary["selected_names"])

    lines = [
        "=== Звіт: Реєстр студентів (Варіант № 6) ===",
        f"Поріг відбору (average >=): {threshold:.2f}",
        f"Усього записів: {total_count}",
        f"Відібрано (average >= {threshold:.2f}): {selected_count}",
        f"Унікальні групи: {', '.join(all_groups) if all_groups else 'відсутні'}",
    ]

    if overall_avg is None:
        lines.append("Середній бал (усі): немає даних")
    else:
        lines.append(f"Середній бал (усі): {overall_avg:.2f}")

    if selected_avg is None:
        lines.append("Середній бал (відібрані): немає даних")
    else:
        lines.append(f"Середній бал (відібрані): {selected_avg:.2f}")

    if best is None:
        lines.append("Найкращий результат: немає даних")
    else:
        lines.append(
            "Найкращий результат: "
            f"{best['full_name']} ({best['group']}, бал {float(best['average']):.2f})"
        )

    lines.append("Кількість студентів за групами (усі):")
    if counts_all:
        for group, count in sorted(counts_all.items()):
            lines.append(f"  {group}: {count}")
    else:
        lines.append("  немає даних")

    lines.append(f"Кількість за групами (average >= {threshold:.2f}):")
    if counts_selected:
        for group, count in sorted(counts_selected.items()):
            lines.append(f"  {group}: {count}")
    else:
        lines.append("  немає даних")

    lines.append(f"Відібрані студенти (average >= {threshold:.2f}):")
    if selected_names:
        for name in selected_names:
            lines.append(f"  - {name}")
    else:
        lines.append("  відбір повернув порожній результат")

    return "\n".join(lines) + "\n"


def write_report(path: Path, text: str) -> None:
    """Створює батьківські каталоги та записує UTF-8 звіт через контекстний менеджер."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as target:
        target.write(text)
