/* host.c WORK LENGTH CALLS: call one function; prints a digest, and ns a call on stderr */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "product.h"
size_t read_inside(const counter *, const uint8_t *, size_t); size_t read_outside(const counter *, const uint8_t *, size_t);
void write_inside(counter *, const uint8_t *, size_t); void write_outside(counter *, const uint8_t *, size_t);
bool grant(counter *, size_t);
int main(int argc, char **argv)
{
    static uint8_t text[4096]; static counter c; volatile size_t vn = strtoul(argv[2], 0, 10);
    size_t n = vn, calls = strtoul(argv[3], 0, 10), digest = 0; const char *w = argv[1];
    for (size_t i = 0; i < sizeof text; i++) text[i] = (uint8_t)(i * 7919 >> 3);
    c.key = argc > 4 ? 1 : 65; c.room = (size_t)1 << 50;
    struct timespec a, b; clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &a);
    if (!strcmp(w, "read_inside")) for (size_t k = 0; k < calls; k++) { c.key = k & 255; digest += read_inside(&c, text, n); }
    else if (!strcmp(w, "read_outside")) for (size_t k = 0; k < calls; k++) { c.key = k & 255; digest += read_outside(&c, text, n); }
    else if (!strcmp(w, "write_inside")) for (size_t k = 0; k < calls; k++) write_inside(&c, text, n);
    else if (!strcmp(w, "write_outside")) for (size_t k = 0; k < calls; k++) write_outside(&c, text, n);
    else for (size_t k = 0; k < calls; k++) digest += grant(&c, text[k & 4095]);
    clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &b);
    printf("%zu %zu %zu\n", digest, c.total, c.room);
    fprintf(stderr, "%.3f\n", ((b.tv_sec - a.tv_sec) * 1e9 + (b.tv_nsec - a.tv_nsec)) / (double)calls);
}
