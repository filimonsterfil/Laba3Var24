import unittest

from core.pieces import KINDS, Piece, rotate_matrix


class TestPieces(unittest.TestCase):
    def test_seven_kinds_of_four_cells(self):
        self.assertEqual(len(KINDS), 7)
        for kind in KINDS:
            for rotation in range(4):
                with self.subTest(kind=kind, rotation=rotation):
                    cells = Piece(kind, rotation=rotation).cells()
                    self.assertEqual(len(set(cells)), 4)

    def test_rotate_matrix_clockwise(self):
        self.assertEqual(rotate_matrix(("ab", "cd")), ("ca", "db"))

    def test_four_rotations_return_to_start(self):
        piece = Piece("T", x=3, y=2)
        turned = piece
        for _ in range(4):
            turned = turned.rotated()
        self.assertEqual(turned, piece)

    def test_rotation_back_and_forth(self):
        piece = Piece("L")
        self.assertEqual(piece.rotated(1).rotated(-1), piece)

    def test_moved_returns_new_piece(self):
        piece = Piece("O", x=4)
        moved = piece.moved(dx=1, dy=2)
        self.assertEqual((moved.x, moved.y), (5, 2))
        self.assertEqual((piece.x, piece.y), (4, 0))


if __name__ == "__main__":
    unittest.main()
