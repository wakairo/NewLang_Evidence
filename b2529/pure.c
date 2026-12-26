/* pure.c: call one range function on 4096-character pieces of a file.
   -DWC or -DFOLD, and -DINNER when the loop calls a function for every character. */
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <ctype.h>
#ifdef INNER
#define NAME(x) x##_call
#else
#define NAME(x) x
#endif
size_t NAME(wc_run)(const uint8_t *, size_t, const bool *, const bool *, size_t *, size_t *, size_t *, size_t *, bool *);
#ifdef INNER
size_t NAME(fold_run)(const uint8_t *, size_t, size_t *, size_t *, size_t);
#else
size_t NAME(fold_run)(const uint8_t *, size_t, size_t *, size_t);
#endif
static bool pr[256], sp[256];
int main(int argc, char **argv)
{
    static uint8_t text[2100000];
    FILE *f = fopen(argv[1], "rb"); size_t n = fread(text, 1, sizeof text, f); int reps = atoi(argv[2]);
    for (int i = 0; i < 256; i++) { pr[i] = isprint(i) != 0; sp[i] = isspace(i) != 0; }
    size_t L = 0, W = 0, pos = 0, top = 0, last = 1, sum = 0; bool in = false;
    struct timespec a, b; clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &a);
    for (int r = 0; r < reps; r++)
        for (size_t at = 0; at < n; )
        {
            size_t m = n - at < 4096 ? n - at : 4096, k;
#ifdef WC
            size_t l, w; k = NAME(wc_run)(text + at, m, pr, sp, &l, &w, &pos, &top, &in); L += l; W += w;
#elif defined INNER
            pos = 0; k = NAME(fold_run)(text + at, m, &last, &pos, 1u << 30); sum += pos;
#else
            pos = 0; k = NAME(fold_run)(text + at, m, &pos, 1u << 30); sum += pos;
#endif
            at += k ? k : 1;
        }
    clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &b);
    printf("%zu %zu %zu %zu %zu %d\n", L, W, top, sum, last, in);
    fprintf(stderr, "%.4f\n", ((b.tv_sec - a.tv_sec) * 1e9 + (b.tv_nsec - a.tv_nsec)) / (double) reps / (double) n);
}
