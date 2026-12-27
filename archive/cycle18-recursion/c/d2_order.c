#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct edge { int before, after; };
bool order(int count, const struct edge *edges, int edge_count, int *result) {
    int *waiting = calloc((size_t)count, sizeof *waiting);
    if (!waiting) return false;
    int used = 0;
    for (int i = 0; i < edge_count; i++) waiting[edges[i].after]++;
    for (int i = 0; i < count; i++) if (waiting[i] == 0) result[used++] = i;
    for (int head = 0; head < used; head++)
        for (int i = 0; i < edge_count; i++)
            if (edges[i].before == result[head] && --waiting[edges[i].after] == 0) result[used++] = edges[i].after;
    free(waiting);
    return used == count;
}
