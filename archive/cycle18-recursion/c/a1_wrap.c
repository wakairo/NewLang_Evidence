#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

void wrap(const char *text, int width, FILE *out) {
    int column = 0;
    while (*text) {
        while (isspace((unsigned char)*text)) text++;
        const char *start = text;
        while (*text && !isspace((unsigned char)*text)) text++;
        int length = (int)(text - start);
        if (length == 0) break;
        if (column > 0 && column + 1 + length > width) { fputc('\n', out); column = 0; }
        if (column > 0) { fputc(' ', out); column++; }
        fwrite(start, 1, (size_t)length, out);
        column += length;
    }
    fputc('\n', out);
}
