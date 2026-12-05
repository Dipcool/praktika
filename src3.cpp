#include "src.h"
#include "src1.h"

bool canPlace(const Board& board, int row, int column, int digit) {
    if (row < 0 || row >= SIDE || column < 0 || column >= SIDE ||
        !isDigit(digit) || board[row][column] != 0) {
        return false;
    }

    const int boxRow = row / BOX_SIDE * BOX_SIDE;
    const int boxColumn = column / BOX_SIDE * BOX_SIDE;
    for (int index = 0; index < SIDE; ++index) {
        if (board[row][index] == digit || board[index][column] == digit ||
            board[boxRow + index / BOX_SIDE][boxColumn + index % BOX_SIDE] == digit) {
            return false;
        }
    }
    return true;
}
