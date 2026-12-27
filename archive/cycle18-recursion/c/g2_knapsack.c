#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int knapsack(const int *weight, const int *worth, int n, int limit) {
    int *best = calloc((size_t)limit + 1, sizeof *best);
    if (!best) return -1;
    for (int i = 0; i < n; i++) for (int w = limit; w >= weight[i]; w--) if (best[w - weight[i]] + worth[i] > best[w]) best[w] = best[w - weight[i]] + worth[i];
    int answer = best[limit];
    free(best);
    return answer;
}
