#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct record { int group, rank, id; };
static bool before(const struct record *a, const struct record *b) { return a->group != b->group ? a->group < b->group : a->rank < b->rank; }
static void merge_sort(struct record *a, struct record *spare, size_t n) {
    if (n < 2) return;
    size_t half = n / 2, i = 0, j = half, k = 0;
    merge_sort(a, spare, half);
    merge_sort(a + half, spare, n - half);
    while (i < half && j < n) spare[k++] = before(&a[j], &a[i]) ? a[j++] : a[i++];
    while (i < half) spare[k++] = a[i++];
    while (j < n) spare[k++] = a[j++];
    memcpy(a, spare, n * sizeof *a);
}
bool sort_records(struct record *a, size_t n) {
    struct record *spare = malloc((n + 1) * sizeof *spare);
    if (!spare) return false;
    merge_sort(a, spare, n);
    free(spare);
    return true;
}
