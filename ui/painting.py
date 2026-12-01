"""Общая функция рисования клетки."""

from PySide6.QtGui import QColor


def draw_block(painter, left: int, top: int, size: int, color: str) -> None:
    """Нарисовать закрашенную клетку с бликом сверху."""
    base = QColor(color)
    painter.fillRect(left + 1, top + 1, size - 2, size - 2, base)
    painter.fillRect(
        left + 1, top + 1, size - 2, max(2, size // 6), base.lighter(140)
    )
