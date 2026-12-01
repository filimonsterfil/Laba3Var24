"""Виджет игрового поля."""

from PySide6.QtCore import QRect, Qt
from PySide6.QtGui import QColor, QFont, QPainter
from PySide6.QtWidgets import QSizePolicy, QWidget

from core.game import Game, GameState
from ui.colors import BOARD_BACKGROUND, GHOST_COLOR, GRID_COLOR, PIECE_COLORS
from ui.painting import draw_block

MESSAGES = {
    GameState.READY: "ТЕТРИС\nНажмите Enter",
    GameState.PAUSED: "ПАУЗА\nP — продолжить",
    GameState.OVER: "ИГРА ОКОНЧЕНА\nEnter — заново",
}


class BoardWidget(QWidget):
    """Рисует поле. Размер клетки зависит от размера окна."""

    def __init__(self, game: Game, parent=None):
        super().__init__(parent)
        self.game = game
        self.show_ghost = True
        self.setMinimumSize(200, 400)
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )

    def cell_size(self) -> int:
        """Наибольшая квадратная клетка, при которой поле помещается."""
        board = self.game.board
        return max(1, min(self.width() // board.width,
                          self.height() // board.height))

    def board_rect(self) -> QRect:
        """Прямоугольник поля, расположенный по центру виджета."""
        size = self.cell_size()
        width = size * self.game.board.width
        height = size * self.game.board.height
        return QRect((self.width() - width) // 2,
                     (self.height() - height) // 2, width, height)

    def paintEvent(self, event):
        painter = QPainter(self)
        try:
            area = self.board_rect()
            painter.fillRect(area, QColor(BOARD_BACKGROUND))
            self._draw_grid(painter, area)
            self._draw_locked(painter, area)
            if self.game.state in (GameState.RUNNING, GameState.PAUSED):
                self._draw_current(painter, area)
            if self.game.state in MESSAGES:
                self._draw_message(painter, area, MESSAGES[self.game.state])
        finally:
            painter.end()

    def _draw_grid(self, painter, area):
        size = self.cell_size()
        painter.setPen(QColor(GRID_COLOR))
        for column in range(self.game.board.width + 1):
            x = area.x() + column * size
            painter.drawLine(x, area.y(), x, area.y() + area.height())
        for row in range(self.game.board.height + 1):
            y = area.y() + row * size
            painter.drawLine(area.x(), y, area.x() + area.width(), y)

    def _draw_locked(self, painter, area):
        size = self.cell_size()
        for y, row in enumerate(self.game.board.cells):
            for x, kind in enumerate(row):
                if kind is not None:
                    draw_block(painter, area.x() + x * size,
                               area.y() + y * size, size, PIECE_COLORS[kind])

    def _draw_current(self, painter, area):
        size = self.cell_size()
        if self.show_ghost:
            painter.setPen(QColor(GHOST_COLOR))
            for x, y in self.game.ghost().cells():
                painter.drawRect(area.x() + x * size + 2,
                                 area.y() + y * size + 2, size - 4, size - 4)
        for x, y in self.game.piece.cells():
            draw_block(painter, area.x() + x * size, area.y() + y * size,
                       size, PIECE_COLORS[self.game.piece.kind])

    def _draw_message(self, painter, area, text):
        painter.fillRect(area, QColor(0, 0, 0, 170))
        font = QFont(self.font())
        font.setPixelSize(max(12, area.width() // 12))
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QColor("#FFFFFF"))
        painter.drawText(area, Qt.AlignmentFlag.AlignCenter, text)
