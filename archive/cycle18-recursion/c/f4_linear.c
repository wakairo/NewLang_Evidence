#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

bool solve_linear(double *a, double *b, int n) {
    for (int c = 0; c < n; c++) {
        int best = c;
        for (int r = c + 1; r < n; r++) if (fabs(a[r * n + c]) > fabs(a[best * n + c])) best = r;
        if (fabs(a[best * n + c]) < 1e-12) return false;
        for (int k = 0; k < n; k++) { double t = a[c * n + k]; a[c * n + k] = a[best * n + k]; a[best * n + k] = t; }
        double t = b[c]; b[c] = b[best]; b[best] = t;
        for (int r = c + 1; r < n; r++) { double f = a[r * n + c] / a[c * n + c]; for (int k = c; k < n; k++) a[r * n + k] -= f * a[c * n + k]; b[r] -= f * b[c]; }
    }
    for (int r = n - 1; r >= 0; r--) { for (int k = r + 1; k < n; k++) b[r] -= a[r * n + k] * b[k]; b[r] /= a[r * n + r]; }
    return true;
}
