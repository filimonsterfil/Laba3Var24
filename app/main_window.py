"""Главное окно приложения."""

from pathlib import Path

from PySide6.QtCore import QEvent, Qt, QTimer
from PySide6.QtGui import QAction, QActionGroup, QKeySequence
from PySide6.QtWidgets import QHBoxLayout, QMainWindow, QWidget

from app.app_controller import AppController
from core.game import MAX_LEVEL, MIN_LEVEL, Game, GameState
from core.records import RecordsStorage
from ui import dialogs
from ui.board_widget import BoardWidget
from ui.side_panel import SidePanel

RECORDS_PATH = Path(__file__).resolve().parent.parent / "data" / "records.json"


class MainWindow(QMainWindow):
    """Окно с меню, игровым полем и боковой панелью."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Тетрис — PPLAB3VAR24")
        self.resize(620, 720)
        self.setMinimumSize(440, 580)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        self.game = Game()
        central = QWidget()
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)
        self.board = BoardWidget(self.game)
        self.panel = SidePanel()
        layout.addWidget(self.board, 1)
        layout.addWidget(self.panel)

        self.pause_action = None
        self.controller = AppController(
            self.game, RecordsStorage(RECORDS_PATH), self
        )
        self._create_menu()
        self.update_actions(self.game.state)
        self.statusBar().showMessage("Нажмите Enter, чтобы начать игру", 8000)
        # Рекорды читаются после показа окна, чтобы ошибка была видна поверх.
        QTimer.singleShot(0, self.controller.load_best)

    def _action(self, menu, text, handler, shortcuts=()):
        """Создать пункт меню с обработчиком и горячими клавишами."""
        action = QAction(text, self)
        action.setShortcuts([QKeySequence(item) for item in shortcuts])
        action.triggered.connect(lambda checked=False: handler())
        menu.addAction(action)
        return action

    def _create_menu(self):
        game_menu = self.menuBar().addMenu("Игра")
        self._action(
            game_menu, "Новая игра", self.controller.new_game, ("F2", "Ctrl+N")
        )
        self.pause_action = self._action(
            game_menu, "Пауза", self.controller.toggle_pause, ("P", "З")
        )
        self._action(game_menu, "Рекорды…", self.controller.show_records,
                     ("Ctrl+R",))
        game_menu.addSeparator()
        self._action(game_menu, "Выход", self.close, ("Ctrl+Q",))

        settings_menu = self.menuBar().addMenu("Настройки")
        level_menu = settings_menu.addMenu("Начальный уровень")
        levels = QActionGroup(self)
        for level in range(MIN_LEVEL, MAX_LEVEL + 1):
            action = QAction(str(level), self)
            action.setCheckable(True)
            action.setChecked(level == self.game.start_level)
            action.triggered.connect(
                lambda checked=False, value=level: self._set_level(value)
            )
            levels.addAction(action)
            level_menu.addAction(action)
        ghost = QAction("Показывать тень фигуры", self)
        ghost.setCheckable(True)
        ghost.setChecked(True)
        ghost.toggled.connect(self._set_ghost)
        settings_menu.addAction(ghost)

        help_menu = self.menuBar().addMenu("Справка")
        self._action(help_menu, "Управление",
                     lambda: dialogs.show_help(self), ("F1",))
        self._action(help_menu, "О программе",
                     lambda: dialogs.show_about(self))

        # Пока открыто меню, фигура не должна падать.
        for menu in (game_menu, settings_menu, help_menu):
            menu.aboutToShow.connect(self.controller.auto_pause)

    def _set_level(self, level):
        self.game.set_start_level(level)
        self.controller.refresh()
        self.statusBar().showMessage(
            f"Начальный уровень {level} будет действовать с новой игры"
            if self.game.state in (GameState.RUNNING, GameState.PAUSED)
            else f"Начальный уровень: {level}"
        )

    def _set_ghost(self, enabled):
        self.board.show_ghost = enabled
        self.board.update()

    def update_actions(self, state):
        """Обновить доступность и название пункта паузы."""
        if self.pause_action is None:
            return
        self.pause_action.setEnabled(
            state in (GameState.RUNNING, GameState.PAUSED)
        )
        paused = state is GameState.PAUSED
        self.pause_action.setText("Продолжить" if paused else "Пауза")

    def keyPressEvent(self, event):
        if not self.controller.handle_key(event):
            super().keyPressEvent(event)

    def changeEvent(self, event):
        # Пауза, если пользователь переключился на другое окно.
        if (event.type() == QEvent.Type.ActivationChange
                and not self.isActiveWindow()
                and hasattr(self, "controller")
                and self.pause_action is not None):
            self.controller.auto_pause()
        super().changeEvent(event)

    def closeEvent(self, event):
        if self.controller.confirm_exit():
            event.accept()
        else:
            event.ignore()
