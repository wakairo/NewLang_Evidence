#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int split_csv(const char *line, char *buffer, size_t size, const char **fields, int max) {
    int count = 0; size_t used = 0;
    for (;;) {
        if (count == max) return -1;
        fields[count++] = buffer + used;
        bool quoted = *line == '"';
        if (quoted) line++;
        for (;; line++) {
            if (*line == 0) { if (quoted) return -1; break; }
            if (quoted && *line == '"') { if (line[1] == '"') line++; else { line++; break; } }
            else if (!quoted && *line == ',') break;
            if (used + 1 >= size) return -1;
            buffer[used++] = *line;
        }
        if (used >= size) return -1;
        buffer[used++] = 0;
        if (*line == 0) return count;
        if (*line++ != ',') return -1;
    }
}
