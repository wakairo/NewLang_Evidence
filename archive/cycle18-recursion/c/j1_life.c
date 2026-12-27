#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

void life(const uint8_t *now, uint8_t *next, int width, int height) {
    for (int y = 0; y < height; y++) for (int x = 0; x < width; x++) {
        int n = 0;
        for (int dy = -1; dy <= 1; dy++) for (int dx = -1; dx <= 1; dx++) if (dx || dy) n += now[(y + dy + height) % height * width + (x + dx + width) % width];
        next[y * width + x] = n == 3 || (n == 2 && now[y * width + x]);
    }
}
