"""Исключения приложения."""


class TetrisError(Exception):
    """Базовая ошибка игры."""


class RecordsError(TetrisError):
    """Не удалось прочитать или сохранить таблицу рекордов."""
