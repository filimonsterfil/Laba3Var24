"""Диалоговые окна."""

from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QHeaderView,
    QInputDialog,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from core.records import DEFAULT_NAME

HELP_TEXT = (
    "← →  — движение\n"
    "↑ или X  — поворот по часовой стрелке\n"
    "Z  — поворот против часовой стрелки\n"
    "↓  — ускорить падение\n"
    "Пробел  — уронить фигуру\n"
    "P  — пауза\n"
    "Enter, F2  — новая игра\n"
    "Ctrl+R  — рекорды\n"
    "Ctrl+Q  — выход"
)


def confirm(parent, title: str, text: str,
            can_skip: bool = True) -> tuple[bool, bool]:
    """Спросить «да или нет». Вернуть ответ и отметку «не спрашивать»."""
    box = QMessageBox(parent)
    box.setWindowTitle(title)
    box.setText(text)
    yes = box.addButton("Да", QMessageBox.ButtonRole.YesRole)
    no = box.addButton("Нет", QMessageBox.ButtonRole.NoRole)
    box.setDefaultButton(no)
    box.setEscapeButton(no)
    skip = None
    if can_skip:
        skip = QCheckBox("Больше не спрашивать")
        box.setCheckBox(skip)
    box.exec()
    accepted = box.clickedButton() == yes
    return accepted, accepted and skip is not None and skip.isChecked()


def ask_name(parent, score: int) -> str:
    """Спросить имя для таблицы рекордов."""
    name, accepted = QInputDialog.getText(
        parent, "Новый рекорд", f"Ваш результат: {score}\nВведите имя:",
    )
    return name if accepted else DEFAULT_NAME


def show_error(parent, text: str) -> None:
    """Показать сообщение об ошибке."""
    QMessageBox.warning(parent, "Ошибка", text)


def show_help(parent) -> None:
    """Показать список клавиш."""
    QMessageBox.information(parent, "Управление", HELP_TEXT)


def show_about(parent) -> None:
    """Показать сведения о программе."""
    QMessageBox.about(
        parent, "О программе",
        "Тетрис\nЛабораторная работа №3, вариант 24.",
    )


class RecordsDialog(QDialog):
    """Окно с таблицей рекордов и кнопкой очистки."""

    HEADERS = ("Имя", "Счёт", "Линии", "Уровень", "Дата")

    def __init__(self, records, parent=None):
        super().__init__(parent)
        self.clear_requested = False
        self.setWindowTitle("Таблица рекордов")
        self.resize(480, 380)

        table = QTableWidget(len(records), len(self.HEADERS))
        table.setHorizontalHeaderLabels(list(self.HEADERS))
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        for row, record in enumerate(records):
            values = (record.name, record.score, record.lines,
                      record.level, record.date)
            for column, value in enumerate(values):
                table.setItem(row, column, QTableWidgetItem(str(value)))

        clear_button = QPushButton("Очистить таблицу")
        clear_button.clicked.connect(self._request_clear)
        close_button = QPushButton("Закрыть")
        close_button.clicked.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addWidget(table)
        layout.addWidget(clear_button)
        layout.addWidget(close_button)

    def _request_clear(self):
        self.clear_requested = True
        self.accept()
