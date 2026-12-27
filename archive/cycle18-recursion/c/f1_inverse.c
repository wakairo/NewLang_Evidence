#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

long gcd(long a, long b) { while (b) { long t = a % b; a = b; b = t; } return a; }
long inverse(long a, long m) {
    long r = m, next = a % m, t = 0, u = 1;
    while (next) { long q = r / next, x = r - q * next; r = next; next = x; x = t - q * u; t = u; u = x; }
    if (r != 1) return -1;
    return t < 0 ? t + m : t;
}
