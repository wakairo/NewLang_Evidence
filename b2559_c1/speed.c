/* median ns per call; "same work" inputs; usage: speed <label> */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "picohttpparser.h"
#include "req.h" /* made from bench.c of C0; see README.md */
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1e9 + t.tv_nsec; }
static int cmp(const void *a, const void *b) { double x = *(const double *)a, y = *(const double *)b; return (x > y) - (x < y); }
static const char small[] = "GET / HTTP/1.1\r\nHost: a\r\n\r\n";
static const char resp[] = "HTTP/1.1 200 OK\r\nServer: h2o\r\nDate: Sat, 26 Dec 2026 15:00:00 GMT\r\nContent-Type: text/html; charset=utf-8\r\n"
                           "Content-Length: 12345\r\nCache-Control: private, max-age=0\r\n\r\n";
static char big[70000], many[40000], src[70000];
static size_t bigl, manyl;
static volatile long sink;
static long once(int w)
{
    const char *m, *p; size_t ml, pl, n = 100; int v, st; static struct phr_header h[100];
    switch (w) {
    case 0: return phr_parse_request(REQ, sizeof(REQ) - 1, &m, &ml, &p, &pl, &v, h, &n, 0);
    case 1: return phr_parse_request(small, sizeof(small) - 1, &m, &ml, &p, &pl, &v, h, &n, 0);
    case 2: return phr_parse_response(resp, sizeof(resp) - 1, &v, &st, &m, &ml, h, &n, 0);
    case 3: return phr_parse_request(REQ, sizeof(REQ) - 2, &m, &ml, &p, &pl, &v, h, &n, sizeof(REQ) - 3); /* one more byte */
    default: {
        struct phr_chunked_decoder d = {0}; const char *b = w == 4 ? big : many; size_t l = w == 4 ? bigl : manyl;
        memcpy(src, b, l); return phr_decode_chunked(&d, src, &l); }
    }
}
int main(int c, char **a)
{
    static const char *name[] = {"request703", "request28", "response", "one-more-byte", "chunked-64K", "chunked-many-10B"};
    bigl = sprintf(big, "10000\r\n"); memset(big + bigl, 'x', 65536); bigl += 65536; bigl += sprintf(big + bigl, "\r\n0\r\n");
    for (int i = 0; i < 1000; ++i) manyl += sprintf(many + manyl, "a\r\n0123456789\r\n");
    manyl += sprintf(many + manyl, "0\r\n");
    (void)c;
    for (int w = 0; w < 6; ++w) {
        double t[31]; long it = w < 4 ? 40000 : 400;
        for (int r = 0; r < 31; ++r) { double s = now(); for (long i = 0; i < it; ++i) sink += once(w); t[r] = (now() - s) / it; }
        qsort(t, 31, sizeof(*t), cmp);
        printf("%s\t%s\t%.1f\n", a[1], name[w], t[15]);
    }
}
