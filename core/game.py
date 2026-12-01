"""Правила игры без привязки к графическому интерфейсу."""

import random
from enum import Enum

from core.board import Board
from core.pieces import KINDS, Piece

# Очки за одновременно убранные строки (умножаются на уровень).
LINE_SCORES = {1: 100, 2: 300, 3: 500, 4: 800}
LINES_PER_LEVEL = 10
MIN_LEVEL = 1
MAX_LEVEL = 10

# Интервал падения фигуры в миллисекундах.
START_INTERVAL = 800
INTERVAL_STEP = 60
MIN_INTERVAL = 80

# Сдвиги, которые пробуются, если фигуру нельзя повернуть на месте.
KICKS = ((0, 0), (-1, 0), (1, 0), (-2, 0), (2, 0), (0, -1))


class GameState(Enum):
    """Состояние игры."""

    READY = "ready"
    RUNNING = "running"
    PAUSED = "paused"
    OVER = "over"


class Game:
    """Состояние партии и действия игрока."""

    def __init__(self, rng: random.Random | None = None):
        self.rng = rng or random.Random()
        self.board = Board()
        self.state = GameState.READY
        self.start_level = MIN_LEVEL
        # Уровень, с которого началась текущая партия.
        self._base_level = MIN_LEVEL
        self.score = 0
        self.lines = 0
        self.piece: Piece | None = None
        self.next_kind: str | None = None
        self._bag: list[str] = []

    @property
    def level(self) -> int:
        """Текущий уровень: растёт через каждые десять строк."""
        return self._base_level + self.lines // LINES_PER_LEVEL

    @property
    def interval(self) -> int:
        """Пауза между шагами падения: чем выше уровень, тем меньше."""
        value = START_INTERVAL - (self.level - 1) * INTERVAL_STEP
        return max(MIN_INTERVAL, value)

    def set_start_level(self, level: int) -> None:
        """Задать начальный уровень для следующей партии."""
        if not MIN_LEVEL <= level <= MAX_LEVEL:
            raise ValueError(
                f"Уровень должен быть от {MIN_LEVEL} до {MAX_LEVEL}"
            )
        self.start_level = level
        # До первой партии новый уровень сразу виден на экране.
        if self.state is GameState.READY:
            self._base_level = level

    def new_game(self) -> None:
        """Начать новую партию."""
        self.board.clear()
        self._base_level = self.start_level
        self.score = 0
        self.lines = 0
        self._bag = []
        self.next_kind = self._take_from_bag()
        self.state = GameState.RUNNING
        self._spawn()

    def pause(self) -> None:
        """Поставить идущую игру на паузу."""
        if self.state is GameState.RUNNING:
            self.state = GameState.PAUSED

    def resume(self) -> None:
        """Продолжить игру после паузы."""
        if self.state is GameState.PAUSED:
            self.state = GameState.RUNNING

    def toggle_pause(self) -> None:
        """Переключить паузу."""
        if self.state is GameState.RUNNING:
            self.pause()
        else:
            self.resume()

    def move(self, dx: int) -> bool:
        """Сдвинуть фигуру влево (-1) или вправо (1)."""
        if self.state is not GameState.RUNNING:
            return False
        return self._try_place(self.piece.moved(dx=dx))

    def rotate(self, direction: int = 1) -> bool:
        """Повернуть фигуру, при необходимости отодвинув её от препятствия."""
        if self.state is not GameState.RUNNING:
            return False
        turned = self.piece.rotated(direction)
        return any(self._try_place(turned.moved(dx, dy)) for dx, dy in KICKS)

    def soft_drop(self) -> bool:
        """Ускорить падение на одну клетку; за это даётся одно очко."""
        if self.state is not GameState.RUNNING:
            return False
        if not self._try_place(self.piece.moved(dy=1)):
            return False
        self.score += 1
        return True

    def hard_drop(self) -> int:
        """Мгновенно уронить фигуру и вернуть пройденное расстояние."""
        if self.state is not GameState.RUNNING:
            return 0
        landing = self.ghost()
        distance = landing.y - self.piece.y
        self.piece = landing
        self.score += 2 * distance
        self._lock_piece()
        return distance

    def step(self) -> None:
        """Один шаг по таймеру: фигура опускается или закрепляется."""
        if self.state is not GameState.RUNNING:
            return
        if not self._try_place(self.piece.moved(dy=1)):
            self._lock_piece()

    def ghost(self) -> Piece | None:
        """Вернуть фигуру в месте, куда она упадёт."""
        if self.piece is None:
            return None
        landing = self.piece
        while self.board.can_place(landing.moved(dy=1)):
            landing = landing.moved(dy=1)
        return landing

    def _try_place(self, candidate: Piece) -> bool:
        """Принять новое положение фигуры, если оно допустимо."""
        if not self.board.can_place(candidate):
            return False
        self.piece = candidate
        return True

    def _take_from_bag(self) -> str:
        """Взять фигуру из «мешка»: в каждых семи идут все виды по разу."""
        if not self._bag:
            self._bag = list(KINDS)
            self.rng.shuffle(self._bag)
        return self._bag.pop()

    def _spawn(self) -> None:
        """Вывести следующую фигуру сверху по центру поля."""
        kind = self.next_kind
        self.next_kind = self._take_from_bag()
        x = 4 if kind == "O" else 3
        self.piece = Piece(kind, x=x, y=0)
        if not self.board.can_place(self.piece):
            self.state = GameState.OVER

    def _lock_piece(self) -> None:
        """Закрепить фигуру, убрать строки, начислить очки."""
        self.board.lock(self.piece)
        removed = self.board.clear_lines()
        if removed:
            self.score += LINE_SCORES[removed] * self.level
            self.lines += removed
        self._spawn()
