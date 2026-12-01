"""Фигуры тетриса (тетрамино)."""

from dataclasses import dataclass, replace

# Начальное положение каждой фигуры; "X" обозначает занятую клетку.
SHAPES = {
    "I": ("....", "XXXX", "....", "...."),
    "O": ("XX", "XX"),
    "T": (".X.", "XXX", "..."),
    "S": (".XX", "XX.", "..."),
    "Z": ("XX.", ".XX", "..."),
    "J": ("X..", "XXX", "..."),
    "L": ("..X", "XXX", "..."),
}

KINDS = tuple(SHAPES)


def rotate_matrix(matrix: tuple[str, ...]) -> tuple[str, ...]:
    """Повернуть квадратную матрицу фигуры по часовой стрелке."""
    return tuple("".join(column) for column in zip(*matrix[::-1]))


def _build_rotations(matrix: tuple[str, ...]) -> tuple:
    """Получить клетки фигуры для всех четырёх поворотов."""
    rotations = []
    for _ in range(4):
        cells = tuple(
            (x, y)
            for y, row in enumerate(matrix)
            for x, value in enumerate(row)
            if value == "X"
        )
        rotations.append(cells)
        matrix = rotate_matrix(matrix)
    return tuple(rotations)


ROTATIONS = {kind: _build_rotations(shape) for kind, shape in SHAPES.items()}


@dataclass(frozen=True)
class Piece:
    """Фигура на поле: вид, номер поворота и положение."""

    kind: str
    x: int = 0
    y: int = 0
    rotation: int = 0

    def cells(self) -> list[tuple[int, int]]:
        """Вернуть координаты занятых клеток на поле."""
        return [
            (self.x + dx, self.y + dy)
            for dx, dy in ROTATIONS[self.kind][self.rotation]
        ]

    def moved(self, dx: int = 0, dy: int = 0) -> "Piece":
        """Вернуть копию фигуры, сдвинутую на dx и dy."""
        return replace(self, x=self.x + dx, y=self.y + dy)

    def rotated(self, direction: int = 1) -> "Piece":
        """Вернуть повёрнутую копию: 1 по часовой стрелке, -1 против."""
        return replace(self, rotation=(self.rotation + direction) % 4)
