/* Time of a version (VERSION linked under the public names) to the original (c_*).
 * Every line is the median of 15 pairs. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "picohttpparser.h"
int c_request(const char *, size_t, const char **, size_t *, const char **, size_t *, int *, struct phr_header *, size_t *, size_t);
int c_response(const char *, size_t, int *, int *, const char **, size_t *, struct phr_header *, size_t *, size_t);
ssize_t c_chunked(struct phr_chunked_decoder *, char *, size_t *);
#define SMALL "GET /index.html HTTP/1.1\r\nHost: example.com\r\nAccept: */*\r\n\r\n"
#define LONG "GET /wp-content/uploads/2010/03/hello-kitty-darth-vader-pink.jpg HTTP/1.1\r\nHost: www.kittyhell.com\r\nUser-Agent: Mozilla/5.0 (Macintosh; U; Intel Mac OS X 10.6; ja-JP-mac; rv:1.9.2.3) Gecko/20100401 Firefox/3.6.3 Pathtraq/0.9\r\nAccept: text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8\r\nAccept-Language: ja,en-us;q=0.7,en;q=0.3\r\nAccept-Encoding: gzip,deflate\r\nAccept-Charset: Shift_JIS,utf-8;q=0.7,*;q=0.7\r\nKeep-Alive: 115\r\nConnection: keep-alive\r\n\r\n"
#define RESPONSE "HTTP/1.1 200 OK\r\nDate: Mon, 01 Jan 2024 00:00:00 GMT\r\nContent-Type: text/html; charset=utf-8\r\nContent-Length: 1256\r\nCache-Control: max-age=604800\r\nVary: Accept-Encoding\r\n\r\n"
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec * 1e-9; }
static int cmp(const void *a, const void *b) { double d = *(double *)a - *(double *)b; return (d > 0) - (d < 0); }
static char chunks[8192], buf[8192], big[4200];
static size_t nchunks, nbig;
static volatile int sink;
static void work(int kind, int v)
{
	struct phr_header h[100];
	const char *m, *p; size_t ml, pl, k = 100; int minor, st;
	if (kind == 0) sink = (v ? phr_parse_request : c_request)(SMALL, sizeof SMALL - 1, &m, &ml, &p, &pl, &minor, h, &k, 0);
	if (kind == 1) sink = (v ? phr_parse_request : c_request)(LONG, sizeof LONG - 1, &m, &ml, &p, &pl, &minor, h, &k, 0);
	if (kind == 2) sink = (v ? phr_parse_response : c_response)(RESPONSE, sizeof RESPONSE - 1, &minor, &st, &m, &ml, h, &k, 0);
	if (kind == 4) sink = (v ? phr_parse_request : c_request)(big, nbig, &m, &ml, &p, &pl, &minor, h, &k, 0);
	if (kind == 3) { struct phr_chunked_decoder d = {0}; size_t z = nchunks; memcpy(buf, chunks, z); sink = (int)(v ? phr_decode_chunked : c_chunked)(&d, buf, &z); }
}
int main(void)
{
	nbig = sprintf(big, "GET / HTTP/1.1\r\nCookie: %04000d\r\n\r\n", 1);
	static const char *const name[] = {"small request", "long request", "response", "chunked", "one value of 4000"};
	for (int i = 0; i < 40; i++) nchunks += sprintf(chunks + nchunks, "40\r\n%064d\r\n", i);
	nchunks += sprintf(chunks + nchunks, "0\r\n");
	for (int kind = 0; kind < 5; kind++) {
		double t[2][15]; int reps = kind == 0 ? 20000 : 5000;
		for (int k = 0; k < 15; k++) for (int v = 0; v < 2; v++) { double z = now(); for (int i = 0; i < reps; i++) work(kind, v); t[v][k] = now() - z; }
		for (int v = 0; v < 2; v++) qsort(t[v], 15, sizeof(double), cmp);
		printf(" | %s %.2f (C %.0f ns)", name[kind], t[1][7] / t[0][7], t[0][7] / reps * 1e9);
	}
	puts("");
}
