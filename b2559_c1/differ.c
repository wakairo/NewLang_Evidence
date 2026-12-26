/* Runs C0 and C1 on the same inputs and compares everything the caller can see.
 * usage: differ [random cases] [seed].  Build: see run.sh (the two versions are renamed c0_ and c1_). */
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "picohttpparser.h"

#define DECL(p)                                                                                                                    \
    int p##phr_parse_request(const char *, size_t, const char **, size_t *, const char **, size_t *, int *, struct phr_header *,    \
                             size_t *, size_t);                                                                                    \
    int p##phr_parse_response(const char *, size_t, int *, int *, const char **, size_t *, struct phr_header *, size_t *, size_t); \
    int p##phr_parse_headers(const char *, size_t, struct phr_header *, size_t *, size_t);                                         \
    ssize_t p##phr_decode_chunked(struct phr_chunked_decoder *, char *, size_t *);                                                 \
    int p##phr_decode_chunked_is_in_data(struct phr_chunked_decoder *);
DECL(c0_)
DECL(c1_)

#define MAXH 5
struct out {
    int ret, minor, status;
    const char *p1, *p2;
    size_t l1, l2, n;
    struct phr_header h[MAXH];
};
static unsigned long cases, by_ret[3], beyond;
static uint64_t rng = 1;
static uint32_t rnd(uint32_t n)
{
    rng ^= rng << 13, rng ^= rng >> 7, rng ^= rng << 17;
    return (uint32_t)((rng >> 11) % n);
}

static void show(const char *what, const char *s, size_t len, size_t a, size_t b)
{
    printf("DIFFERENT %s len=%zu a=%zu b=%zu: ", what, len, a, b);
    for (size_t i = 0; i < len; ++i)
        printf(s[i] > 32 && s[i] < 127 ? "%c" : "\\x%02x", (unsigned char)s[i]);
    puts("");
    exit(1);
}

static void run(int version, int kind, const char *s, size_t len, size_t cap, size_t last, struct out *o)
{
    memset(o, 0x5a, sizeof(*o));
    o->n = cap;
#define CALL(f) (version ? c1_##f : c0_##f)
    if (kind == 0)
        o->ret = CALL(phr_parse_request)(s, len, &o->p1, &o->l1, &o->p2, &o->l2, &o->minor, o->h, &o->n, last);
    else if (kind == 1)
        o->ret = CALL(phr_parse_response)(s, len, &o->minor, &o->status, &o->p1, &o->l1, o->h, &o->n, last);
    else
        o->ret = CALL(phr_parse_headers)(s, len, o->h, &o->n, last);
}

/* the input is copied to a block of exactly its size, so that ASan sees any read beyond it */
static void head(int kind, const char *src, size_t len, size_t cap, size_t last)
{
    struct out a, b;
    char *s = malloc(len ? len : 1);
    memcpy(s, src, len);
    run(0, kind, s, len, cap, last, &a);
    run(1, kind, s, len, cap, last, &b);
    ++cases, ++by_ret[a.ret < 0 ? -a.ret : 0];
    if (memcmp(&a, &b, offsetof(struct out, h)) != 0 || memcmp(a.h, b.h, a.n * sizeof(a.h[0])) != 0)
        show(kind == 0 ? "request" : kind == 1 ? "response" : "headers", s, len, cap, last);
    beyond += memcmp(a.h, b.h, sizeof(a.h)) != 0;
    free(s);
}
static void head_all(const char *s, size_t len)
{
    for (int kind = 0; kind < 3; ++kind)
        for (size_t cap = 0; cap <= 3; ++cap)
            head(kind, s, len, cap, 0);
    for (int kind = 0; kind < 3; ++kind)
        for (size_t last = 1; last <= len + 3; ++last)
            head(kind, s, len, MAXH, last);
}

/* cut: the pieces are cut[0], cut[1], ...; the last piece takes the rest */
static void chunked(const char *src, size_t len, const size_t *cut, size_t ncut, struct phr_chunked_decoder start)
{
    struct phr_chunked_decoder d[2] = {start, start};
    size_t at = 0;
    for (size_t i = 0; i <= ncut && at <= len; ++i) {
        size_t n = i < ncut && cut[i] < len - at ? cut[i] : len - at, sz[2] = {n, n};
        char *b[2] = {malloc(n ? n : 1), malloc(n ? n : 1)};
        memcpy(b[0], src + at, n), memcpy(b[1], src + at, n);
        ssize_t r0 = c0_phr_decode_chunked(&d[0], b[0], &sz[0]), r1 = c1_phr_decode_chunked(&d[1], b[1], &sz[1]);
        ++cases, ++by_ret[r0 < 0 ? -r0 : 0];
        if (r0 != r1 || sz[0] != sz[1] || memcmp(b[0], b[1], n) != 0 || d[0].bytes_left_in_chunk != d[1].bytes_left_in_chunk ||
            d[0].consume_trailer != d[1].consume_trailer || d[0]._hex_count != d[1]._hex_count || d[0]._state != d[1]._state ||
            c0_phr_decode_chunked_is_in_data(&d[0]) != c1_phr_decode_chunked_is_in_data(&d[1]))
            show("chunked", src, len, i, start._state);
        free(b[0]), free(b[1]);
        at += n;
        if (at == len)
            break;
        /* go on also after an error or the end: the state left behind is visible too */
    }
}

static void every_string(const char *abc, size_t n, size_t max, bool body)
{
    char s[16];
    size_t idx[16];
    for (size_t len = 0; len <= max; ++len) {
        memset(idx, 0, sizeof(idx));
        for (;;) {
            for (size_t i = 0; i < len; ++i)
                s[i] = abc[idx[i]];
            if (body) {
                for (char t = 0; t < 2; ++t)
                    for (size_t cut = 0; cut <= len; ++cut)
                        chunked(s, len, &cut, 1, (struct phr_chunked_decoder){.consume_trailer = t});
            } else {
                for (size_t last = 0; last <= len; ++last)
                    head(2, s, len, 2, last);
            }
            size_t i = 0;
            while (i < len && ++idx[i] == n)
                idx[i++] = 0;
            if (i == len)
                break;
        }
    }
}

static const char *const heads[] = {
    "GET / HTTP/1.0\r\n\r\n", "\r\nGET  /a?b=c HTTP/1.1\nHost: x\r\nfoo:\tb \t\r\n  c\t\r\n\n", "\nP / HTTP/1.9\r\na:\r\n\r\nrest",
    "HTTP/1.1 200 OK\r\nA: 1\r\n b\n\r\n", "HTTP/1.0   404\nK:v\r\n\r\n", "HTTP/1.1 599  no  way \r\n\r\n",
    "Host: example.com\r\nCookie: \r\n\r\n", "a:b\n\tc \t\r\nd:e\n\n",
};
static const char *const bodies[] = {
    "b\r\nhello world\r\n0\r\n", "6;c=hi\r\nhello \r\n5\nworld\r\r\n0\r\na: b\r\nc: d\r\n\r\nGET /",
    "1\nx\n2\nyz\n00\n\n", "0fFfFfFfFfFfFfFf\r\nabc", "ffffffffffffffff0\r\n", "a\r\n0123456789\r\n0\r\n\r\r\nz",
};
#define COUNT(x) (sizeof(x) / sizeof((x)[0]))

static size_t mutate(char *s, size_t len, size_t max, const char *abc, size_t nabc)
{
    for (uint32_t k = rnd(4); k != 0; --k) {
        size_t at = rnd((uint32_t)len + 1);
        char c = rnd(4) == 0 ? (char)rnd(256) : abc[rnd((uint32_t)nabc)];
        switch (rnd(4)) {
        case 0:
            if (at < len)
                s[at] = c;
            break;
        case 1:
            if (len < max)
                memmove(s + at + 1, s + at, len - at), s[at] = c, ++len;
            break;
        case 2:
            if (at < len)
                memmove(s + at, s + at + 1, len - at - 1), --len;
            break;
        default: {
            size_t n = rnd(12), from = rnd((uint32_t)len + 1);
            if (n > len - from)
                n = len - from;
            if (len + n <= max) {
                char t[12];
                memcpy(t, s + from, n);
                memmove(s + at + n, s + at, len - at);
                memcpy(s + at, t, n);
                len += n;
            }
        }
        }
    }
    return len;
}

int main(int argc, char **argv)
{
    unsigned long n = argc > 1 ? strtoul(argv[1], NULL, 0) : 1000000;
    rng = argc > 2 ? strtoul(argv[2], NULL, 0) : 1;
    char s[256];

    /* every byte value at every place of every sample, and every prefix */
    for (size_t i = 0; i < COUNT(heads); ++i) {
        size_t len = strlen(heads[i]);
        for (size_t k = 0; k <= len; ++k)
            head_all(heads[i], k);
        for (size_t k = 0; k < len; ++k)
            for (int c = 0; c < 256; ++c) {
                memcpy(s, heads[i], len);
                s[k] = (char)c;
                for (int kind = 0; kind < 3; ++kind)
                    head(kind, s, len, MAXH, 0), head(kind, s, len, MAXH, k);
            }
    }
    printf("every byte:   %lu\n", cases);
    every_string("\r\n: a", 5, 7, false);
    printf("+every head:  %lu\n", cases);
    every_string("\r\n012;", 6, 6, true);
    printf("+every body:  %lu\n", cases);
    for (int t = 0; t < 2; ++t)
        for (size_t i = 0; i < COUNT(bodies); ++i)
            for (int c = -1; c < 256; ++c)
                for (size_t k = 0; k < strlen(bodies[i]); ++k) {
                    size_t cut = k, len = strlen(bodies[i]);
                    memcpy(s, bodies[i], len);
                    if (c >= 0)
                        s[k] = (char)c;
                    chunked(s, len, &cut, 1, (struct phr_chunked_decoder){.consume_trailer = (char)t});
                }
    printf("+body bytes:  %lu\n", cases);
    for (unsigned long i = 0; i < n; ++i) {
        const char *m = heads[rnd(COUNT(heads))];
        size_t len = strlen(m);
        memcpy(s, m, len);
        len = mutate(s, len, 200, "\r\n :\tH/1.09a|~", 14);
        if (rnd(3) == 0)
            len = rnd((uint32_t)len + 1);
        head((int)rnd(3), s, len, rnd(MAXH + 1), rnd(2) ? 0 : rnd((uint32_t)len + 4));
        m = bodies[rnd(COUNT(bodies))];
        len = strlen(m);
        memcpy(s, m, len);
        len = mutate(s, len, 200, "\r\n0123afF;g", 11);
        size_t cut[8];
        for (int k = 0; k < 8; ++k)
            cut[k] = rnd(12);
        struct phr_chunked_decoder d = {.consume_trailer = (char)rnd(2)};
        if (rnd(4) == 0) { /* a state that an earlier call can have left */
            d._state = (char)rnd(6);
            d._hex_count = d._state == 0 ? (char)rnd(17) : 0;
            d.bytes_left_in_chunk = d._state == 0   ? (d._hex_count ? rnd(256) : 0)
                                    : d._state == 1 ? rnd(20)
                                    : d._state == 2 ? 1 + rnd(20)
                                                    : 0;
        }
        chunked(s, len, cut, rnd(9), d);
    }
    printf("+random:      %lu\nC0 returned >=0 %lu, -1 %lu, -2 %lu; headers beyond num_headers differ in %lu\nall same\n", cases, by_ret[0],
           by_ret[1], by_ret[2], beyond);
    return 0;
}
