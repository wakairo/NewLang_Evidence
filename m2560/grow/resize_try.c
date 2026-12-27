/* Hand-written C17 for the provisional try_resize (#2560). Not compiler output.
   The allocator hook forces the three cases: same address, moved, no room. */
#include <assert.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct { uint32_t *p; size_t n; } HeapArray;
enum { REAL, MOVE, FAIL } mode; static int asked_zero, moved, stayed;
static void *re(void *p, size_t old, size_t size) {
    asked_zero += size == 0;
    if (mode == FAIL) return NULL;
    if (mode == MOVE) { void *q = malloc(size); if (!q) return NULL; if (p) memcpy(q, p, old < size ? old : size); free(p); return q; }
    return realloc(p, size);
}
static bool try_resize(HeapArray *w, size_t n) {
    if (n > (size_t)PTRDIFF_MAX / sizeof *w->p) return false;
    if (n == 0) { free(w->p); *w = (HeapArray){0}; return true; }
    uintptr_t before = (uintptr_t)w->p; size_t old = w->n;
    uint32_t *q = re(w->p, old * sizeof *q, n * sizeof *q);
    if (!q) return false;
    if (n > old) memset(q + old, 0, (n - old) * sizeof *q);
    if ((uintptr_t)q == before) stayed++; else moved++;
    *w = (HeapArray){q, n};
    return true;
}
int main(void) {
    HeapArray a = {0}; uint32_t model[65] = {0}; size_t len = 0; int no = 0; uint32_t x = 1;
    for (int k = 0; k < 200000; k++) {
        x = x * 1664525u + 1013904223u; size_t n = (x >> 8) % 65; mode = (x >> 20) % 3;
        if ((x >> 24) % 50 == 0) n = SIZE_MAX / 2;
        bool ok = try_resize(&a, n);
        if (ok) { for (size_t i = len; i < n; i++) model[i] = 0; len = n; } else no++;
        assert(a.n == len);
        for (size_t i = 0; i < len; i++) assert(a.p[i] == model[i]);
        if (len) { size_t i = x % len; a.p[i] = model[i] = x; }
    }
    free(a.p); assert(asked_zero == 0);
    printf("same address %d, moved %d, false %d\n", stayed, moved, no);
}
