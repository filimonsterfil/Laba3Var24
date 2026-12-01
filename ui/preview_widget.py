"""Окошко со следующей фигурой."""

from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QWidget

from core.pieces import Piece
from ui.colors import BOARD_BACKGROUND, PIECE_COLORS
from ui.painting import draw_block

CELL = 26


class PreviewWidget(QWidget):
    """Показывает фигуру, которая появится следующей."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.kind = None
        self.setFixedSize(CELL * 5, CELL * 4)

    def set_kind(self, kind: str | None) -> None:
        """Запомнить фигуру и перерисовать окошко."""
        self.kind = kind
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        try:
            painter.fillRect(self.rect(), QColor(BOARD_BACKGROUND))
            if self.kind is None:
                return
            cells = Piece(self.kind).cells()
            xs = [x for x, _ in cells]
            ys = [y for _, y in cells]
            # Смещения, чтобы фигура оказалась по центру.
            left = (self.width() - (max(xs) - min(xs) + 1) * CELL) // 2
            top = (self.height() - (max(ys) - min(ys) + 1) * CELL) // 2
            for x, y in cells:
                draw_block(painter, left + (x - min(xs)) * CELL,
                           top + (y - min(ys)) * CELL, CELL,
                           PIECE_COLORS[self.kind])
        finally:
            painter.end()
