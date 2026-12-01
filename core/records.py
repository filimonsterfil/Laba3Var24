"""Таблица рекордов в файле JSON."""

import json
import os
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path

from core.errors import RecordsError

DEFAULT_NAME = "Игрок"
MAX_NAME_LENGTH = 20
LIMIT = 10


@dataclass(frozen=True)
class Record:
    """Один результат в таблице рекордов."""

    name: str
    score: int
    lines: int
    level: int
    date: str

    @classmethod
    def from_dict(cls, data: dict) -> "Record":
        """Создать запись из словаря, проверив типы значений."""
        record = cls(**data)
        numbers = (record.score, record.lines, record.level)
        if not all(type(value) is int and value >= 0 for value in numbers):
            raise ValueError("Числовые поля должны быть неотрицательными")
        if not isinstance(record.name, str) or not isinstance(record.date, str):
            raise ValueError("Имя и дата должны быть строками")
        return record


class RecordsStorage:
    """Чтение и запись десяти лучших результатов."""

    def __init__(self, path: str | Path, limit: int = LIMIT):
        self.path = Path(path)
        self.limit = limit

    def load(self) -> list[Record]:
        """Прочитать рекорды. Если файла ещё нет, список пуст."""
        try:
            with self.path.open("r", encoding="utf-8") as file:
                data = json.load(file)
            if not isinstance(data, list):
                raise ValueError("Ожидался список записей")
            records = [Record.from_dict(item) for item in data]
        except FileNotFoundError:
            return []
        except (OSError, ValueError, TypeError) as error:
            raise RecordsError(
                f"Не удалось прочитать таблицу рекордов: {error}"
            ) from error
        return self._best_first(records)

    def best_score(self) -> int:
        """Вернуть лучший результат или 0."""
        records = self.load()
        return records[0].score if records else 0

    def qualifies(self, score: int) -> bool:
        """Проверить, попадает ли результат в таблицу."""
        if score <= 0:
            return False
        records = self.load()
        return len(records) < self.limit or score > records[-1].score

    def add(self, name: str, score: int,
            lines: int, level: int) -> list[Record]:
        """Добавить результат и сохранить таблицу."""
        name = name.strip()[:MAX_NAME_LENGTH] or DEFAULT_NAME
        record = Record(name, score, lines, level, date.today().isoformat())
        records = self._best_first(self.load() + [record])
        self._save(records)
        return records

    def clear(self) -> None:
        """Очистить таблицу, в том числе повреждённую."""
        self._save([])

    def _best_first(self, records: list[Record]) -> list[Record]:
        ordered = sorted(records, key=lambda item: item.score, reverse=True)
        return ordered[: self.limit]

    def _save(self, records: list[Record]) -> None:
        """Записать файл через временный, чтобы не испортить старые данные."""
        temporary = self.path.with_suffix(".tmp")
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with temporary.open("w", encoding="utf-8") as file:
                json.dump(
                    [asdict(record) for record in records],
                    file, ensure_ascii=False, indent=2,
                )
            os.replace(temporary, self.path)
        except OSError as error:
            raise RecordsError(
                f"Не удалось сохранить таблицу рекордов: {error}"
            ) from error
