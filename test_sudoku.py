import unittest
from random import Random

from sudoku import (
    DIGITS, DIFFICULTIES, PUZZLES, UNITS, Game, conflicting_cells, new_puzzle, solve,
)


class SolverTests(unittest.TestCase):
    def test_detects_duplicates_in_each_kind_of_unit(self):
        for pair in [(0, 4), (0, 36), (0, 10)]:
            with self.subTest(pair=pair):
                board = [0] * 81
                for cell in pair:
                    board[cell] = 7
                self.assertEqual(conflicting_cells(board), frozenset(pair))

    def test_marks_every_occurrence_of_a_repeated_digit(self):
        board = [0] * 81
        for cell in (0, 3, 6):
            board[cell] = 4
        self.assertEqual(conflicting_cells(board), frozenset({0, 3, 6}))

    def test_empty_cells_are_not_duplicates(self):
        self.assertEqual(conflicting_cells([0] * 81), frozenset())

    def test_solver_completes_all_template_boards_without_changing_givens(self):
        for level, template in PUZZLES.items():
            with self.subTest(level=level):
                board = list(map(int, template))
                initial = board.copy()
                solution = solve(board)
                self.assertEqual(board, initial)
                self.assertIsNotNone(solution)
                for unit in UNITS:
                    self.assertEqual({solution[cell] for cell in unit}, DIGITS)
                self.assertTrue(all(not digit or digit == solution[i] for i, digit in enumerate(board)))

    def test_solver_rejects_invalid_length(self):
        for length in (0, 80, 82):
            with self.subTest(length=length):
                self.assertIsNone(solve([0] * length))

    def test_solver_rejects_invalid_digit(self):
        for value in (-1, 10, 2.5, True):
            with self.subTest(value=value):
                self.assertIsNone(solve([value] + [0] * 80))

    def test_solver_rejects_conflicting_givens(self):
        board = [0] * 81
        board[2] = board[8] = 1
        self.assertIsNone(solve(board))

    def test_solver_rejects_unsolvable_board_without_duplicate_givens(self):
        board = list(range(1, 9)) + [0] * 73
        board[17] = 9
        self.assertFalse(conflicting_cells(board))
        self.assertIsNone(solve(board))


class PuzzleTests(unittest.TestCase):
    def test_each_level_produces_a_valid_board_with_expected_clue_count(self):
        for level, count in zip(DIFFICULTIES, (40, 34, 28)):
            for seed in range(5):
                with self.subTest(level=level, seed=seed):
                    puzzle = new_puzzle(level, Random(seed))
                    self.assertEqual(len(puzzle.givens), 81)
                    self.assertEqual(sum(digit != 0 for digit in puzzle.givens), count)
                    self.assertFalse(conflicting_cells(puzzle.solution))
                    self.assertNotIn(0, puzzle.solution)
                    self.assertTrue(all(
                        not digit or digit == puzzle.solution[i]
                        for i, digit in enumerate(puzzle.givens)
                    ))

    def test_seed_can_repeat_a_board_or_produce_a_different_one(self):
        level = DIFFICULTIES[0]
        first = new_puzzle(level, Random(1))
        self.assertEqual(first, new_puzzle(level, Random(1)))
        self.assertNotEqual(first, new_puzzle(level, Random(2)))


class GameTests(unittest.TestCase):
    def setUp(self):
        self.puzzle = new_puzzle(DIFFICULTIES[0], Random(76))
        self.game = Game(self.puzzle)
        self.first_blank = self.puzzle.givens.index(0)
        self.first_given = next(i for i, digit in enumerate(self.puzzle.givens) if digit)

    def fill_solution(self):
        for index, solution in enumerate(self.puzzle.solution):
            if self.game.is_editable(index):
                self.game.set_value(index, solution)

    def wrong_digit(self, index):
        return self.puzzle.solution[index] % 9 + 1

    def test_player_can_enter_and_clear_a_digit(self):
        index = self.first_blank
        digit = self.puzzle.solution[index]
        self.assertTrue(self.game.set_value(index, digit))
        self.assertEqual(self.game.values[index], digit)
        self.assertFalse(self.game.set_value(index, digit))
        self.assertTrue(self.game.clear(index))
        self.assertEqual(self.game.values[index], 0)
        self.assertFalse(self.game.clear(index))

    def test_givens_and_out_of_bounds_cells_are_protected(self):
        for index in (self.first_given, -1, 81):
            with self.subTest(index=index):
                self.assertFalse(self.game.set_value(index, 4))
                self.assertFalse(self.game.clear(index))
                self.assertFalse(self.game.toggle_note(index, 3))
        self.assertEqual(tuple(self.game.values), self.puzzle.givens)
        self.assertIsNone(self.game.undo())

    def test_invalid_input_does_not_change_anything(self):
        for digit in (-1, 10, True, "4"):
            with self.subTest(digit=digit):
                self.assertFalse(self.game.set_value(self.first_blank, digit))
        self.assertEqual(tuple(self.game.values), self.puzzle.givens)
        self.assertIsNone(self.game.undo())

    def test_notes_toggle_independently(self):
        index = self.first_blank
        self.assertTrue(self.game.toggle_note(index, 2))
        self.assertTrue(self.game.toggle_note(index, 9))
        self.assertEqual(self.game.notes[index], frozenset({2, 9}))
        self.assertTrue(self.game.toggle_note(index, 2))
        self.assertEqual(self.game.notes[index], frozenset({9}))
        self.assertEqual(self.game.values[index], 0)

    def test_notes_reject_invalid_digits_and_filled_cells(self):
        index = self.first_blank
        for digit in (0, 10, True, "3"):
            with self.subTest(digit=digit):
                self.assertFalse(self.game.toggle_note(index, digit))
        self.game.set_value(index, 8)
        self.assertFalse(self.game.toggle_note(index, 2))
        self.assertFalse(self.game.notes[index])

    def test_clear_removes_notes_and_undo_restores_them(self):
        index = self.first_blank
        self.game.toggle_note(index, 6)
        self.assertTrue(self.game.clear(index))
        self.assertFalse(self.game.notes[index])
        self.assertEqual(self.game.undo(), index)
        self.assertEqual(self.game.notes[index], frozenset({6}))

    def test_undo_restores_values_and_notes_in_reverse_order(self):
        index = self.first_blank
        self.game.toggle_note(index, 6)
        self.game.set_value(index, 5)
        self.assertFalse(self.game.notes[index])
        self.game.clear(index)
        self.assertEqual(self.game.undo(), index)
        self.assertEqual(self.game.values[index], 5)
        self.assertEqual(self.game.undo(), index)
        self.assertEqual(self.game.values[index], 0)
        self.assertEqual(self.game.notes[index], frozenset({6}))
        self.assertEqual(self.game.undo(), index)
        self.assertFalse(self.game.notes[index])
        self.assertIsNone(self.game.undo())

    def test_check_counts_empty_cells_and_identifies_incorrect_entries(self):
        index = self.first_blank
        initial = self.game.check()
        self.assertFalse(initial.incorrect)
        self.assertFalse(initial.conflicts)
        self.game.set_value(index, self.wrong_digit(index))
        result = self.game.check()
        self.assertEqual(result.empty, initial.empty - 1)
        self.assertEqual(result.incorrect, frozenset({index}))

    def test_check_reports_both_cells_with_a_duplicate(self):
        index, given = next(
            (index, given)
            for unit in UNITS
            for index in unit if not self.puzzle.givens[index]
            for given in unit if self.puzzle.givens[given]
        )
        self.game.set_value(index, self.puzzle.givens[given])
        self.assertTrue({index, given} <= self.game.check().conflicts)

    def test_hint_fills_selected_cell_and_can_be_undone(self):
        index = self.first_blank
        self.game.set_value(index, self.wrong_digit(index))
        self.assertEqual(self.game.hint(index), index)
        self.assertEqual(self.game.values[index], self.puzzle.solution[index])
        self.assertEqual(self.game.undo(), index)
        self.assertEqual(self.game.values[index], self.wrong_digit(index))

    def test_hint_uses_first_blank_if_selected_cell_is_fixed(self):
        self.assertEqual(self.game.hint(self.first_given), self.first_blank)
        self.assertEqual(self.game.values[self.first_blank], self.puzzle.solution[self.first_blank])
        self.assertEqual(self.game.values[self.first_given], self.puzzle.givens[self.first_given])

    def test_completion_requires_correct_digits_and_hint_can_fix_a_full_board(self):
        self.assertFalse(self.game.is_complete())
        self.fill_solution()
        self.assertTrue(self.game.is_complete())
        self.assertIsNone(self.game.hint(self.first_blank))
        self.game.set_value(self.first_blank, self.wrong_digit(self.first_blank))
        self.assertFalse(self.game.is_complete())
        self.assertEqual(self.game.hint(self.first_given), self.first_blank)
        self.assertTrue(self.game.is_complete())

    def test_restart_restores_givens_and_clears_notes_and_history(self):
        second_blank = self.puzzle.givens.index(0, self.first_blank + 1)
        self.game.set_value(self.first_blank, 4)
        self.game.toggle_note(second_blank, 6)
        self.game.restart()
        self.assertEqual(tuple(self.game.values), self.puzzle.givens)
        self.assertFalse(any(self.game.notes))
        self.assertIsNone(self.game.undo())
        self.assertFalse(self.game.is_complete())


if __name__ == "__main__":
    unittest.main()
