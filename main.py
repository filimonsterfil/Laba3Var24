"""Точка входа приложения PPLAB3VAR24."""

import sys
import traceback
from pathlib import Path

from PySide6.QtWidgets import QApplication, QMessageBox

from app.main_window import MainWindow


def show_unexpected_error(error_type, error, error_traceback):
    """Показать непредвиденную ошибку, не завершая приложение."""
    traceback.print_exception(error_type, error, error_traceback)
    QMessageBox.critical(
        None, "Ошибка", f"Произошла непредвиденная ошибка:\n{error}"
    )


def main():
    """Создать приложение и показать главное окно."""
    app = QApplication(sys.argv)
    app.setApplicationName("PPLAB3VAR24")
    sys.excepthook = show_unexpected_error

    # Путь к таблице стилей относительно корня проекта.
    style_path = Path(__file__).parent / "resources" / "styles" / "theme.qss"
    if style_path.exists():
        app.setStyleSheet(style_path.read_text(encoding="utf-8"))

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
