import tempfile
import unittest
from pathlib import Path

from core.errors import RecordsError
from core.records import DEFAULT_NAME, RecordsStorage


class TestRecords(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = Path(self.folder.name) / "data" / "records.json"
        self.storage = RecordsStorage(self.path, limit=3)

    def tearDown(self):
        self.folder.cleanup()

    def test_no_file_means_empty_table(self):
        self.assertEqual(self.storage.load(), [])
        self.assertEqual(self.storage.best_score(), 0)

    def test_records_are_sorted_and_limited(self):
        for score in (100, 400, 200, 300):
            self.storage.add("Аня", score, 1, 1)
        scores = [record.score for record in self.storage.load()]
        self.assertEqual(scores, [400, 300, 200])

    def test_qualifies(self):
        self.assertFalse(self.storage.qualifies(0))
        for score in (100, 200, 300):
            self.storage.add("Аня", score, 1, 1)
        self.assertFalse(self.storage.qualifies(100))
        self.assertTrue(self.storage.qualifies(150))

    def test_empty_name_replaced(self):
        records = self.storage.add("   ", 10, 0, 1)
        self.assertEqual(records[0].name, DEFAULT_NAME)

    def test_broken_file(self):
        self.path.parent.mkdir()
        for text in ("{", "{}", '[{"name": "x"}]',
                     '[{"name":"x","score":-1,"lines":0,"level":1,"date":""}]'):
            with self.subTest(text=text):
                self.path.write_text(text, encoding="utf-8")
                with self.assertRaises(RecordsError):
                    self.storage.load()

    def test_clear_repairs_broken_file(self):
        self.path.parent.mkdir()
        self.path.write_text("oops", encoding="utf-8")
        self.storage.clear()
        self.assertEqual(self.storage.load(), [])

    def test_cannot_save(self):
        # Вместо папки стоит обычный файл, поэтому запись невозможна.
        blocker = Path(self.folder.name) / "file"
        blocker.write_text("", encoding="utf-8")
        storage = RecordsStorage(blocker / "records.json")
        with self.assertRaises(RecordsError):
            storage.clear()


if __name__ == "__main__":
    unittest.main()
