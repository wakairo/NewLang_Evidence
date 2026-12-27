#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void permute(int *items, int n, int at, FILE *out) {
    if (at == n) { for (int i = 0; i < n; i++) fprintf(out, "%d%c", items[i], i + 1 < n ? ' ' : '\n'); return; }
    for (int i = at; i < n; i++) {
        int t = items[at]; items[at] = items[i]; items[i] = t;
        permute(items, n, at + 1, out);
        t = items[at]; items[at] = items[i]; items[i] = t;
    }
}
void permutations(int *items, int n, FILE *out) { permute(items, n, 0, out); }
