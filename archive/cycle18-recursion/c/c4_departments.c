#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct department { int parent; int people; };   /* parent is -1 at the top */
int total(const struct department *d, int count, int which) {
    int sum = d[which].people;
    for (int i = 0; i < count; i++) if (d[i].parent == which) sum += total(d, count, i);
    return sum;
}
void totals(const struct department *d, int count, int *out) { for (int i = 0; i < count; i++) out[i] = total(d, count, i); }
