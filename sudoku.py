"""Правила и состояние игры в судоку."""

from dataclasses import dataclass
from random import Random

SIZE = 9
BOX_SIZE = 3
DIGITS = frozenset(range(1, SIZE + 1))

ROWS = tuple(
    tuple(row * SIZE + column for column in range(SIZE))
    for row in range(SIZE)
)
COLUMNS = tuple(zip(*ROWS))
BOXES = tuple(
    tuple((row + dr) * SIZE + column + dc
          for dr in range(BOX_SIZE) for dc in range(BOX_SIZE))
    for row in range(0, SIZE, BOX_SIZE)
    for column in range(0, SIZE, BOX_SIZE)
)
UNITS = ROWS + COLUMNS + BOXES
PEERS = tuple(
    frozenset(cell for unit in UNITS if index in unit for cell in unit) - {index}
    for index in range(SIZE * SIZE)
)


def conflicting_cells(board):
    """Найти все занятые клетки с повтором в строке, столбце или блоке."""
    conflicts = set()
    for unit in UNITS:
        seen = {}
        for index in unit:
            digit = board[index]
            if not digit:
                continue
            if digit in seen:
                conflicts.update((seen[digit], index))
            else:
                seen[digit] = index
    return frozenset(conflicts)


def solve(givens):
    """Вернуть решение поля или None, если поле некорректно или неразрешимо."""
    if len(givens) != SIZE * SIZE:
        return None
    if any(type(value) is not int or not 0 <= value <= SIZE for value in givens):
        return None
    if conflicting_cells(givens):
        return None

    board = list(givens)

    def fill():
        best_index = None
        best_choices = DIGITS
        for index, value in enumerate(board):
            if value:
                continue
            choices = DIGITS.difference(board[peer] for peer in PEERS[index])
            if not choices:
                return False
            if best_index is None or len(choices) < len(best_choices):
                best_index = index
                best_choices = choices
        if best_index is None:
            return True

        for digit in sorted(best_choices):
            board[best_index] = digit
            if fill():
                return True
        board[best_index] = 0
        return False

    return tuple(board) if fill() else None


# Поля с единственным решением. Ноль обозначает пустую клетку.
PUZZLES = {
    "Лёгкий": (
        "000428950"
        "060007482"
        "824900070"
        "070004100"
        "000150237"
        "901003008"
        "600790823"
        "030540019"
        "000030060"
    ),
    "Средний": (
        "095640070"
        "000020050"
        "200900004"
        "002003046"
        "070510039"
        "080764001"
        "020000090"
        "800206005"
        "530000207"
    ),
    "Сложный": (
        "080970200"
        "006030084"
        "200000076"
        "861700000"
        "300061000"
        "000042000"
        "400000000"
        "027000000"
        "600007413"
    ),
}
DIFFICULTIES = tuple(PUZZLES)


@dataclass(frozen=True)
class Puzzle:
    givens: tuple[int, ...]
    solution: tuple[int, ...]


def new_puzzle(difficulty, rng=None):
    """Создать вариант поля перестановкой цифр и симметриями квадрата."""
    rng = rng if rng is not None else Random()
    template = PUZZLES[difficulty]
    digits = [0, *rng.sample(range(1, SIZE + 1), SIZE)]
    rows = list(range(SIZE))
    columns = list(range(SIZE))
    if rng.choice((False, True)):
        rows.reverse()
    if rng.choice((False, True)):
        columns.reverse()
    transpose = rng.choice((False, True))

    givens = tuple(
        digits[int(template[column * SIZE + row if transpose else row * SIZE + column])]
        for row in rows
        for column in columns
    )
    solution = solve(givens)
    if solution is None:
        raise ValueError("Исходное поле судоку не имеет решения")
    return Puzzle(givens, solution)


@dataclass(frozen=True)
class CheckResult:
    empty: int
    incorrect: frozenset[int]
    conflicts: frozenset[int]


class Game:
    def __init__(self, puzzle):
        self.puzzle = puzzle
        self.restart()

    def restart(self):
        self.values = list(self.puzzle.givens)
        self.notes = [frozenset()] * len(self.values)
        self._history = []

    def is_editable(self, index):
        return 0 <= index < len(self.values) and not self.puzzle.givens[index]

    def set_value(self, index, value):
        if not self.is_editable(index) or type(value) is not int or not 0 <= value <= SIZE:
            return False
        return self._change_cell(index, value, frozenset())

    def clear(self, index):
        return self.set_value(index, 0)

    def toggle_note(self, index, digit):
        if not self.is_editable(index) or self.values[index]:
            return False
        if type(digit) is not int or digit not in DIGITS:
            return False
        return self._change_cell(index, 0, self.notes[index] ^ {digit})

    def _change_cell(self, index, value, notes):
        if (self.values[index], self.notes[index]) == (value, notes):
            return False
        self._history.append((index, self.values[index], self.notes[index]))
        self.values[index] = value
        self.notes[index] = notes
        return True

    def hint(self, index):
        if self.is_editable(index) and self.values[index] != self.puzzle.solution[index]:
            target = index
        else:
            target = next((cell for cell, value in enumerate(self.values) if not value), None)
            if target is None:
                target = next(
                    (cell for cell, (value, solution) in enumerate(zip(self.values, self.puzzle.solution))
                     if value != solution),
                    None,
                )
        if target is not None:
            self.set_value(target, self.puzzle.solution[target])
        return target

    def undo(self):
        if not self._history:
            return None
        index, value, notes = self._history.pop()
        self.values[index] = value
        self.notes[index] = notes
        return index

    def check(self):
        incorrect = frozenset(
            index for index, (digit, solution) in enumerate(zip(self.values, self.puzzle.solution))
            if digit and digit != solution
        )
        return CheckResult(self.values.count(0), incorrect, conflicting_cells(self.values))

    def is_complete(self):
        return tuple(self.values) == self.puzzle.solution
