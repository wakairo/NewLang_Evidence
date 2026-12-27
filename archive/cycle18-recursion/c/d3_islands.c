#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void sink(char *board, int width, int height, int x, int y) {
    if (x < 0 || y < 0 || x >= width || y >= height || board[y * width + x] != '1') return;
    board[y * width + x] = '0';
    sink(board, width, height, x + 1, y);
    sink(board, width, height, x - 1, y);
    sink(board, width, height, x, y + 1);
    sink(board, width, height, x, y - 1);
}
int islands(char *board, int width, int height) {
    int count = 0;
    for (int y = 0; y < height; y++) for (int x = 0; x < width; x++) if (board[y * width + x] == '1') { count++; sink(board, width, height, x, y); }
    return count;
}
