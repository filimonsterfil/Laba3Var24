"""Игровое поле."""

from core.pieces import Piece

WIDTH = 10
HEIGHT = 20


class Board:
    """Поле из клеток. Пустая клетка хранит None, занятая — вид фигуры."""

    def __init__(self, width: int = WIDTH, height: int = HEIGHT):
        self.width = width
        self.height = height
        self.clear()

    def clear(self) -> None:
        """Очистить всё поле."""
        self.cells = [[None] * self.width for _ in range(self.height)]

    def can_place(self, piece: Piece) -> bool:
        """Проверить, что фигура внутри поля и не пересекает занятые клетки."""
        return all(
            0 <= x < self.width
            and 0 <= y < self.height
            and self.cells[y][x] is None
            for x, y in piece.cells()
        )

    def lock(self, piece: Piece) -> None:
        """Закрепить фигуру на поле."""
        for x, y in piece.cells():
            self.cells[y][x] = piece.kind

    def clear_lines(self) -> int:
        """Удалить заполненные строки и вернуть их количество."""
        remaining = [row for row in self.cells if None in row]
        removed = self.height - len(remaining)
        empty_rows = [[None] * self.width for _ in range(removed)]
        self.cells = empty_rows + remaining
        return removed
