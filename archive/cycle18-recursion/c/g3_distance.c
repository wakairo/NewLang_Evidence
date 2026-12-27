#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int edit_distance(const char *a, const char *b) {
    int n = (int)strlen(a), m = (int)strlen(b);
    int *row = malloc(((size_t)m + 1) * sizeof *row);
    if (!row) return -1;
    for (int j = 0; j <= m; j++) row[j] = j;
    for (int i = 1; i <= n; i++) {
        int corner = row[0]; row[0] = i;
        for (int j = 1; j <= m; j++) { int cost = corner + (a[i - 1] != b[j - 1]); corner = row[j]; if (row[j] + 1 < cost) cost = row[j] + 1; if (row[j - 1] + 1 < cost) cost = row[j - 1] + 1; row[j] = cost; }
    }
    int answer = row[m];
    free(row);
    return answer;
}
