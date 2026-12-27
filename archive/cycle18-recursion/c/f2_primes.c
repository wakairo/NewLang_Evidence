#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int primes(int n, int *out) {
    bool *composite = calloc((size_t)n + 1, 1);
    if (!composite) return -1;
    int count = 0;
    for (int i = 2; i <= n; i++) { if (composite[i]) continue; out[count++] = i; for (long j = (long)i * i; j <= n; j += i) composite[j] = true; }
    free(composite);
    return count;
}
