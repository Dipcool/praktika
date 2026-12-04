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
