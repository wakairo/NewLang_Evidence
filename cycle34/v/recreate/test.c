/* Runs the C of route.nl with random ops and a failing malloc, next to a small model. */
#include <stdio.h>
#include <stdlib.h>
#include "host.h"
#include "route.h"
static uint64_t in[2100], got[9000][3]; static int n, calls, live; static unsigned char fails[3000];
uint64_t host_get(uint64_t i) { return in[i]; }
void host_out(uint64_t c, uint64_t a, uint64_t b) { got[n][0] = c; got[n][1] = a; got[n++][2] = b; }
void *__real_malloc(size_t); void __real_free(void *);
void *__wrap_malloc(size_t s) { if (fails[calls++ % 3000]) return 0; live++; return __real_malloc(s); }
void __wrap_free(void *p) { if (p) live--; __real_free(p); }
struct r { uint64_t limit, used, epoch; };
static int k; static long wrong, renewed, kept, swapped, runs;
static void want(uint64_t c, uint64_t a, uint64_t b) { if (k >= n || got[k][0] != c || got[k][1] != a || got[k][2] != b) wrong++; k++; }
int main(void) {
    srand(34);
    for (int t = 0; t < 3000; t++, runs++) {
        int m = t % 300 == 0 ? 1000 : rand() % 30, rate = rand() % 3 * 20, c = 0; n = k = calls = 0;
        in[0] = m; for (int i = 0; i < m; i++) in[2 * i + 1] = 1 + rand() % 3, in[2 * i + 2] = rand() % 120;
        for (int i = 0; i < 3000; i++) fails[i] = rand() % 100 < rate;
        pilot_main();
        struct r x = {100, 0, 1}, y = {50, 0, 2};
        if (fails[c++]) want(9, 1, 0);
        else if (fails[c++]) want(9, 2, 0);
        else {
            for (int i = 0; i < m; i++) {
                uint64_t op = in[2 * i + 1], a = in[2 * i + 2];
                if (op == 1) { if (fails[c++]) want(1, 9, i), kept++; else x = (struct r){a, 0, i}, want(1, 0, i), renewed++; }
                else if (op == 2) { uint64_t e = a > x.limit - x.used ? 4 : 0; if (!e) x.used += a; want(2, e, a); }
                else { struct r z = x; x = y; y = z; swapped++; }
            }
            want(100, x.epoch, x.used); want(100, y.epoch, y.used);
        }
        if (k != n || live || c != calls) wrong++;
    }
    printf("runs %ld, renewed %ld, kept the old one without memory %ld, swapped %ld, wrong %ld\n", runs, renewed, kept, swapped, wrong);
    return wrong != 0;
}
