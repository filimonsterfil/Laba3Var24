import random
import unittest

from core.game import MIN_INTERVAL, Game, GameState
from core.pieces import KINDS, Piece


class TestGame(unittest.TestCase):
    def setUp(self):
        self.game = Game(random.Random(1))
        self.game.new_game()

    def test_new_game_state(self):
        self.assertIs(self.game.state, GameState.RUNNING)
        self.assertEqual((self.game.score, self.game.lines), (0, 0))
        self.assertIn(self.game.next_kind, KINDS)

    def test_bag_contains_every_kind(self):
        game = Game(random.Random(5))
        taken = [game._take_from_bag() for _ in range(7)]
        self.assertEqual(sorted(taken), sorted(KINDS))

    def test_move_stops_at_wall(self):
        for _ in range(20):
            self.game.move(-1)
        self.assertEqual(min(x for x, _ in self.game.piece.cells()), 0)
        self.assertFalse(self.game.move(-1))

    def test_rotation_near_wall_shifts_piece(self):
        self.game.piece = Piece("I", x=-2, y=5, rotation=1)
        self.assertTrue(self.game.rotate())
        self.assertTrue(self.game.board.can_place(self.game.piece))

    def test_pause_blocks_actions(self):
        self.game.pause()
        before = self.game.piece
        self.assertFalse(self.game.move(1))
        self.assertFalse(self.game.rotate())
        self.game.step()
        self.assertEqual(self.game.piece, before)
        self.game.toggle_pause()
        self.assertIs(self.game.state, GameState.RUNNING)

    def test_step_moves_down(self):
        y = self.game.piece.y
        self.game.step()
        self.assertEqual(self.game.piece.y, y + 1)

    def test_soft_drop_gives_point(self):
        self.assertTrue(self.game.soft_drop())
        self.assertEqual(self.game.score, 1)

    def test_hard_drop_locks_piece(self):
        distance = self.game.hard_drop()
        self.assertEqual(self.game.score, 2 * distance)
        occupied = sum(cell is not None
                       for row in self.game.board.cells for cell in row)
        self.assertEqual(occupied, 4)

    def test_clearing_four_lines(self):
        for y in range(16, 20):
            self.game.board.cells[y] = ["T"] * 9 + [None]
        # Вертикальная палка встаёт в свободный правый столбец.
        self.game.piece = Piece("I", x=7, y=16, rotation=1)
        self.game.step()
        self.assertEqual(self.game.lines, 4)
        self.assertEqual(self.game.score, 800)

    def test_level_and_speed_grow(self):
        start = self.game.interval
        self.game.lines = 10
        self.assertEqual(self.game.level, 2)
        self.assertLess(self.game.interval, start)
        self.game.lines = 1000
        self.assertEqual(self.game.interval, MIN_INTERVAL)

    def test_wrong_start_level(self):
        for level in (0, 11):
            with self.assertRaises(ValueError):
                self.game.set_start_level(level)

    def test_start_level_applies_to_next_game(self):
        self.game.set_start_level(5)
        self.assertEqual(self.game.level, 1)
        self.game.new_game()
        self.assertEqual(self.game.level, 5)

    def test_game_over_when_no_space(self):
        for _ in range(40):
            self.game.hard_drop()
        self.assertIs(self.game.state, GameState.OVER)
        self.assertEqual(self.game.hard_drop(), 0)


if __name__ == "__main__":
    unittest.main()
