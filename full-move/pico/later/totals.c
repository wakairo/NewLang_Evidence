/* The counters of the decoder, which four.c does not reach: the same body, the same
 * pieces and the same counters at the start, to C0 and to P2. All that is left is compared. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "picohttpparser.h"
ssize_t c0_phr_decode_chunked(struct phr_chunked_decoder *, char *, size_t *);
ssize_t p2_phr_decode_chunked(struct phr_chunked_decoder *, char *, size_t *);
static unsigned long long x = 2559;
static unsigned rnd(unsigned n) { x ^= x << 13; x ^= x >> 7; x ^= x << 17; return (unsigned)((x >> 20) % n); }
int main(void)
{
	unsigned long kinds[3] = {0}, over = 0;
	for (int t = 0; t < 300000; t++) {
		char s[400]; size_t n = 0;
		for (unsigned k = rnd(4); k; k--) { unsigned z = 1 + rnd(60); n += sprintf(s + n, "%x%s\r\n%0*d\r\n", z, rnd(2) ? "" : "; a", (int)z, 0); }
		if (rnd(2)) n += sprintf(s + n, "0\r\n");
		struct phr_chunked_decoder a, b; memset(&a, 0, sizeof a);
		if (rnd(4)) { a._total_overhead = 102400 - 200 + rnd(400); a._total_read = a._total_overhead + (rnd(3) ? a._total_overhead / 3 - 200 + rnd(400) : rnd(200000)); }
		b = a;
		for (size_t at = 0;;) {
			size_t len = rnd(3) ? rnd(120) : n; if (len > n - at) len = n - at;
			char p[400], q[400]; size_t i = len, j = len; memcpy(p, s + at, len); memcpy(q, s + at, len);
			unsigned long long o = a._total_overhead;
			ssize_t r = c0_phr_decode_chunked(&a, p, &i), u = p2_phr_decode_chunked(&b, q, &j);
			if (r != u || i != j || memcmp(p, q, i + (r > 0 ? r : 0)) || memcmp(&a, &b, sizeof a)) { printf("DIFFERENT step %d: %zd %zd, %zu %zu, read %llu %llu, overhead %llu %llu\n", t, r, u, i, j, (unsigned long long)a._total_read, (unsigned long long)b._total_read, (unsigned long long)a._total_overhead, (unsigned long long)b._total_overhead); return 1; }
			kinds[r < 0 ? -r : 0]++; over += r == -1 && a._total_overhead != o; at += len;
			if (r != -2 || at == n) break;
		}
	}
	printf("same: >=0 %lu, -1 %lu (%lu for too much overhead), -2 %lu\n", kinds[0], kinds[1], over, kinds[2]);
}
