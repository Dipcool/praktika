#ifndef SUDOKU_SRC_H
#define SUDOKU_SRC_H

#include <array>

constexpr int SIDE = 9;
constexpr int BOX_SIDE = 3;
using Board = std::array<std::array<int, SIDE>, SIDE>;

#endif
