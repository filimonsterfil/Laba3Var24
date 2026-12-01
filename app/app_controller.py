"""Связь правил игры, таймера и интерфейса."""

from functools import partial

from PySide6.QtCore import QObject, Qt, QTimer

from core.errors import RecordsError
from core.game import Game, GameState
from core.records import RecordsStorage
from ui import dialogs


class AppController(QObject):
    """Обрабатывает действия игрока и обновляет окно."""

    def __init__(self, game: Game, storage: RecordsStorage, window):
        super().__init__(window)
        self.game = game
        self.storage = storage
        self.window = window
        self.best = 0
        # Отметки «не спрашивать» действуют только до закрытия программы.
        self.skip_confirm = {"restart": False, "exit": False}
        self._result_saved = True

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._on_tick)

        window.panel.new_button.clicked.connect(self.new_game)
        window.panel.pause_button.clicked.connect(self.toggle_pause)
        self.refresh()

    def load_best(self) -> None:
        """Прочитать лучший результат; об ошибке сообщить пользователю."""
        try:
            self.best = self.storage.best_score()
        except RecordsError as error:
            dialogs.show_error(self.window, str(error))
        self.refresh()

    def new_game(self) -> None:
        """Начать партию, спросив подтверждение, если игра ещё идёт."""
        if self.game.state in (GameState.RUNNING, GameState.PAUSED):
            if not self._confirm("restart", "Новая игра",
                                 "Начать заново? Текущий результат пропадёт."):
                return
        self.game.new_game()
        self._result_saved = False
        self.refresh()
        self.timer.start(self.game.interval)

    def toggle_pause(self) -> None:
        """Поставить на паузу или продолжить."""
        self.game.toggle_pause()
        self.refresh()

    def auto_pause(self) -> None:
        """Пауза, когда открыто меню или окно потеряло активность."""
        self.game.pause()
        self.refresh()

    def confirm_exit(self) -> bool:
        """Разрешить ли закрытие приложения."""
        if not self._confirm("exit", "Выход", "Закрыть игру?"):
            return False
        self.timer.stop()
        return True

    def handle_key(self, event) -> bool:
        """Выполнить действие по клавише. Вернуть True, если клавиша наша."""
        key = event.key()
        letter = event.text().lower()
        if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if self.game.state in (GameState.READY, GameState.OVER):
                self.new_game()
            return True
        if key == Qt.Key.Key_Left:
            self.game.move(-1)
        elif key == Qt.Key.Key_Right:
            self.game.move(1)
        elif key == Qt.Key.Key_Down:
            self.game.soft_drop()
        # Русские буквы стоят на тех же клавишах, что X и Z.
        elif key == Qt.Key.Key_Up or letter in ("x", "ч"):
            self.game.rotate(1)
        elif letter in ("z", "я"):
            self.game.rotate(-1)
        elif key == Qt.Key.Key_Space:
            # Удерживаемый пробел не должен ронять фигуры одну за другой.
            if not event.isAutoRepeat():
                self.game.hard_drop()
        else:
            return False
        self.refresh()
        return True

    def show_records(self) -> None:
        """Открыть таблицу рекордов."""
        was_running = self.game.state is GameState.RUNNING
        self.auto_pause()
        try:
            records = self.storage.load()
        except RecordsError as error:
            dialogs.show_error(self.window, str(error))
            self._clear_records("Файл повреждён. Очистить таблицу рекордов?")
        else:
            dialog = dialogs.RecordsDialog(records, self.window)
            dialog.exec()
            if dialog.clear_requested:
                self._clear_records("Удалить все рекорды?")
        if was_running:
            self.game.resume()
        self.refresh()

    def refresh(self) -> None:
        """Перерисовать окно, настроить таймер и проверить конец игры."""
        self.window.panel.refresh(self.game, self.best)
        self.window.board.update()
        self.window.update_actions(self.game.state)
        # Скорость падения растёт вместе с уровнем.
        interval = self.game.interval
        if self.timer.isActive() and self.timer.interval() != interval:
            self.timer.setInterval(interval)
        if self.game.state is GameState.OVER and not self._result_saved:
            self._result_saved = True
            self.timer.stop()
            # Диалог открывается после того, как поле успеет перерисоваться.
            # Результат передаётся сразу, чтобы новая партия его не стёрла.
            QTimer.singleShot(0, partial(
                self._save_result,
                self.game.score, self.game.lines, self.game.level,
            ))

    def _on_tick(self) -> None:
        if self.game.state is GameState.RUNNING:
            self.game.step()
            self.refresh()

    def _save_result(self, score: int, lines: int, level: int) -> None:
        """Записать результат, если он попал в таблицу рекордов."""
        try:
            if self.storage.qualifies(score):
                name = dialogs.ask_name(self.window, score)
                self.storage.add(name, score, lines, level)
                self.best = self.storage.best_score()
        except RecordsError as error:
            dialogs.show_error(self.window, str(error))
        self.refresh()

    def _clear_records(self, question: str) -> None:
        """Очистить таблицу рекордов после подтверждения."""
        accepted, _ = dialogs.confirm(
            self.window, "Рекорды", question, can_skip=False
        )
        if not accepted:
            return
        try:
            self.storage.clear()
            self.best = 0
        except RecordsError as error:
            dialogs.show_error(self.window, str(error))

    def _confirm(self, name: str, title: str, text: str) -> bool:
        """Подтверждение действия с паузой на время вопроса."""
        if self.skip_confirm[name]:
            return True
        was_running = self.game.state is GameState.RUNNING
        self.auto_pause()
        accepted, skip = dialogs.confirm(self.window, title, text)
        self.skip_confirm[name] = skip
        if not accepted and was_running:
            self.game.resume()
            self.refresh()
        return accepted
