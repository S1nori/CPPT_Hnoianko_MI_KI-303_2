"""Детерміноване форматування звіту та власний контекстний менеджер запису."""

from pathlib import Path
from types import TracebackType
from typing import TextIO

from kzp_lab07.models import RegistrySummary


class ManagedReportWriter:
    """Контекстний менеджер безпечного запису UTF-8 звіту з гарантованим закриттям."""

    def __init__(self, path: Path | str, encoding: str = "utf-8") -> None:
        """Зберігає цільовий шлях і початковий стан потоку."""
        self.path = Path(path)
        self.encoding = encoding
        self._stream: TextIO | None = None
        self.closed = False

    def __enter__(self) -> TextIO:
        """Створює батьківські каталоги та відкриває файл для запису."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._stream = self.path.open("w", encoding=self.encoding, newline="\n")
        self.closed = False
        return self._stream

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> bool:
        """Закриває потік у будь-якому випадку, не пригнічуючи виняток."""
        if self._stream is not None:
            self._stream.close()
            self.closed = self._stream.closed
        return False


def format_classic_report(summary: RegistrySummary) -> str:
    """Формує базову частину звіту, повністю сумісну зі звітом ЛР № 6."""
    threshold_text = f"{summary.threshold:.2f}"
    lines = [
        "=== Звіт: Реєстр студентів (Варіант № 6) ===",
        f"Поріг відбору (average >=): {threshold_text}",
        f"Усього записів: {summary.total_count}",
        f"Відібрано (average >= {threshold_text}): {summary.selected_count}",
        f"Унікальні групи: {', '.join(summary.groups) if summary.groups else 'немає даних'}",
        (
            f"Середній бал (усі): {summary.overall_average:.2f}"
            if summary.overall_average is not None
            else "Середній бал (усі): немає даних"
        ),
        (
            f"Середній бал (відібрані): {summary.selected_average:.2f}"
            if summary.selected_average is not None
            else "Середній бал (відібрані): немає даних"
        ),
        (
            f"Найкращий результат: {summary.best_student.full_name} "
            f"({summary.best_student.group}, бал {summary.best_student.average:.2f})"
            if summary.best_student is not None
            else "Найкращий результат: немає даних"
        ),
        "Кількість студентів за групами (усі):",
    ]
    if summary.group_counts:
        lines.extend(f"  {group}: {count}" for group, count in summary.group_counts)
    else:
        lines.append("  немає даних")

    lines.append(f"Кількість за групами (average >= {threshold_text}):")
    if summary.selected_group_counts:
        lines.extend(f"  {group}: {count}" for group, count in summary.selected_group_counts)
    else:
        lines.append("  відбір повернув порожній результат")

    lines.append(f"Відібрані студенти (average >= {threshold_text}):")
    if summary.selected_names:
        lines.extend(f"  - {name}" for name in summary.selected_names)
    else:
        lines.append("  відбір повернув порожній результат")

    return "\n".join(lines) + "\n"


def format_report(summary: RegistrySummary) -> str:
    """Формує повний звіт ЛР № 7: сумісний блок ЛР № 6 плюс рейтинг груп (OOP)."""
    lines = [format_classic_report(summary).rstrip("\n")]
    lines.append("--- Рейтинг (об'єктна модель, ЛР № 7) ---")
    if summary.top_rated is not None:
        lines.append(
            f"Найвищий рейтинг: {summary.top_rated.full_name} "
            f"({summary.top_rated.group}, рейтинг {summary.top_rated.rating():.2f})"
        )
    else:
        lines.append("Найвищий рейтинг: немає даних")

    lines.append("Рейтинг груп (середній поліморфний бал):")
    if summary.group_ratings:
        lines.extend(f"  {group}: {value:.2f}" for group, value in summary.group_ratings)
    else:
        lines.append("  немає даних")

    return "\n".join(lines) + "\n"


def write_report(text: str, path: Path | str) -> Path:
    """Записує текст звіту у UTF-8 через ManagedReportWriter."""
    writer = ManagedReportWriter(path)
    with writer as file:
        file.write(text)
    return writer.path
