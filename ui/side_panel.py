"""Боковая панель: следующая фигура, счёт и кнопки."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget

from core.game import Game, GameState
from ui.preview_widget import PreviewWidget

STATS = (
    ("score", "СЧЁТ"),
    ("lines", "ЛИНИИ"),
    ("level", "УРОВЕНЬ"),
    ("best", "РЕКОРД"),
)


class SidePanel(QWidget):
    """Показывает сведения о партии и кнопки управления."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(170)
        layout = QVBoxLayout(self)
        layout.setSpacing(4)

        title = QLabel("СЛЕДУЮЩАЯ")
        title.setObjectName("caption")
        layout.addWidget(title)
        self.preview = PreviewWidget()
        layout.addWidget(self.preview, 0, Qt.AlignmentFlag.AlignHCenter)

        self.values = {}
        for key, text in STATS:
            caption = QLabel(text)
            caption.setObjectName("caption")
            value = QLabel("0")
            value.setObjectName("value")
            self.values[key] = value
            layout.addWidget(caption)
            layout.addWidget(value)

        layout.addStretch()
        self.new_button = QPushButton("Новая игра")
        self.pause_button = QPushButton("Пауза")
        for button in (self.new_button, self.pause_button):
            # Кнопки не забирают фокус, чтобы стрелки и пробел шли в игру.
            button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            layout.addWidget(button)

    def refresh(self, game: Game, best: int) -> None:
        """Обновить надписи по состоянию игры."""
        self.values["score"].setText(str(game.score))
        self.values["lines"].setText(str(game.lines))
        self.values["level"].setText(str(game.level))
        self.values["best"].setText(str(max(best, game.score)))
        active = game.state in (GameState.RUNNING, GameState.PAUSED)
        self.preview.set_kind(game.next_kind if active else None)
        self.pause_button.setEnabled(active)
        paused = game.state is GameState.PAUSED
        self.pause_button.setText("Продолжить" if paused else "Пауза")
