import unittest

from core.board import Board
from core.pieces import Piece


class TestBoard(unittest.TestCase):
    def setUp(self):
        self.board = Board()

    def test_piece_inside_empty_board(self):
        self.assertTrue(self.board.can_place(Piece("O", x=0, y=0)))

    def test_piece_outside_borders(self):
        for x, y in ((-1, 0), (9, 0), (0, 19)):
            with self.subTest(x=x, y=y):
                self.assertFalse(self.board.can_place(Piece("O", x=x, y=y)))

    def test_cannot_overlap_locked_piece(self):
        self.board.lock(Piece("O", x=0, y=18))
        self.assertFalse(self.board.can_place(Piece("O", x=1, y=18)))
        self.assertTrue(self.board.can_place(Piece("O", x=2, y=18)))

    def test_clear_full_lines_and_shift_down(self):
        self.board.cells[19] = ["I"] * 10
        self.board.cells[18] = ["I"] * 10
        self.board.cells[17][0] = "T"
        self.assertEqual(self.board.clear_lines(), 2)
        self.assertEqual(self.board.cells[19][0], "T")
        self.assertEqual(len(self.board.cells), 20)

    def test_incomplete_line_stays(self):
        self.board.cells[19] = ["I"] * 9 + [None]
        self.assertEqual(self.board.clear_lines(), 0)


if __name__ == "__main__":
    unittest.main()
