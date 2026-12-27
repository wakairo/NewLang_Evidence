#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static bool allowed(const int board[81], int at, int digit) {
    int row = at / 9, column = at % 9, box = row / 3 * 27 + column / 3 * 3;
    for (int i = 0; i < 9; i++)
        if (board[row * 9 + i] == digit || board[i * 9 + column] == digit || board[box + i / 3 * 9 + i % 3] == digit) return false;
    return true;
}
bool solve(int board[81], int at) {
    while (at < 81 && board[at]) at++;
    if (at == 81) return true;
    for (int digit = 1; digit <= 9; digit++)
        if (allowed(board, at, digit)) { board[at] = digit; if (solve(board, at + 1)) return true; board[at] = 0; }
    return false;
}
