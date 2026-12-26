/* Track B が書いた試験（Evidence 68f94c41b の b2559_c1_changes/long.c）。V が読み、1つだけ変えた：余分の数の欄は、続きがある時だけ比べる
 * （終わりか誤りの後の decoder は、契約U8で使われない）。1つの版の名前は、組み立てる時に決める。 */
/* Long chunked bodies: C0 and C1 must agree call by call, including the counters, on both sides of the overhead limit, which four.c (at most
 * 6,000 bytes) never reaches. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "picohttpparser.h"
ssize_t c0_phr_decode_chunked(struct phr_chunked_decoder *, char *, size_t *);
ssize_t c1_phr_decode_chunked(struct phr_chunked_decoder *, char *, size_t *);
static unsigned long long seed = 2559;
static unsigned rnd(unsigned n) { seed ^= seed << 13, seed ^= seed >> 7, seed ^= seed << 17; return (unsigned)((seed >> 20) % n); }
static char s[1 << 20], a[1 << 20], b[1 << 20];
int main(void)
{
    unsigned long calls = 0, refused = 0, ended = 0, unfinished = 0;
    for (int body = 0; body < 3000; ++body) {
        size_t n = 0, most = 120000 + rnd(200000), extra = rnd(60), data = 1 + rnd(40), at = 0, piece = rnd(3) ? 1 + rnd(5000) : 1 + rnd(200000);
        /* about half of the bodies have close to three bytes of overhead for each byte of data */
        if (rnd(2)) extra = 3 * data > 6 ? 3 * data - 6 + rnd(3) : 0;
        while (n < most) {
            n += (size_t)sprintf(s + n, "%zx", data);
            if (extra) { s[n++] = ';'; memset(s + n, 'e', extra - 1); n += extra - 1; }
            memcpy(s + n, "\r\n", 2), n += 2; memset(s + n, 'D', data); n += data; memcpy(s + n, "\r\n", 2), n += 2;
        }
        if (rnd(4)) memcpy(s + n, "0\r\n\r\n", 5), n += 5;
        struct phr_chunked_decoder d[2]; memset(d, 0, sizeof(d)); d[0].consume_trailer = d[1].consume_trailer = (char)rnd(2);
        ssize_t r = -2;
        while (r == -2 && at < n) {
            size_t k = rnd(2) ? piece : 1 + rnd((unsigned)piece); if (k > n - at) k = n - at;
            size_t x = k, y = k; memcpy(a, s + at, k), memcpy(b, s + at, k);
            r = c0_phr_decode_chunked(&d[0], a, &x); ssize_t q = c1_phr_decode_chunked(&d[1], b, &y); ++calls;
            if (r != q || x != y || memcmp(a, b, k) || memcmp(&d[0].bytes_left_in_chunk, &d[1].bytes_left_in_chunk, sizeof(size_t)) || d[0]._state != d[1]._state ||
                d[0]._hex_count != d[1]._hex_count || (r == -2 && (d[0]._total_read != d[1]._total_read || d[0]._total_overhead != d[1]._total_overhead)))
                return printf("DIFFERENT body %d at %zu: %zd %zd, overhead %llu of %llu\n", body, at, r, q, (unsigned long long)d[0]._total_overhead, (unsigned long long)d[0]._total_read), 1;
            at += k;
        }
        refused += r == -1, ended += r >= 0, unfinished += r == -2;
    }
    printf("same: %lu calls; refused %lu, ended %lu, unfinished %lu\n", calls, refused, ended, unfinished); return 0;
}
