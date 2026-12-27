#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static size_t lower(const int *a, size_t n, int v, bool after) {
    size_t low = 0, high = n;
    while (low < high) { size_t middle = low + (high - low) / 2; if (a[middle] < v || (after && a[middle] == v)) low = middle + 1; else high = middle; }
    return low;
}
bool range(const int *a, size_t n, int v, size_t *first, size_t *end) { *first = lower(a, n, v, false); *end = lower(a, n, v, true); return *first < *end; }
