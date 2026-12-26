/* 1つの版の時間。speed REPEAT：入力ごとに、1回あたりのナノ秒（15回の中央の値） */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "picohttpparser.h"
#define SMALL "GET / HTTP/1.1\r\nHost: a\r\n\r\n"
#define MIDDLE "GET /index.html HTTP/1.1\r\nHost: example.com\r\nUser-Agent: curl/8.5.0\r\nAccept: */*\r\n\r\n"
#define LONG "GET /shop/items/2026/12/a-long-name-of-a-thing.html?from=list&page=3 HTTP/1.1\r\nHost: www.example.com\r\nUser-Agent: Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36\r\nAccept: text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,*/*;q=0.8\r\nAccept-Language: ja,en-US;q=0.7,en;q=0.3\r\nAccept-Encoding: gzip, deflate, br\r\nReferer: https://www.example.com/shop/list?page=3\r\nConnection: keep-alive\r\nCookie: session=0123456789abcdef0123456789abcdef; theme=dark; seen=1,2,3,5,8,13,21,34,55,89\r\n\r\n"
#define RESPONSE "HTTP/1.1 200 OK\r\nServer: h2o\r\nDate: Mon, 01 Jan 2024 00:00:00 GMT\r\nContent-Type: text/html; charset=utf-8\r\nContent-Length: 1256\r\nCache-Control: max-age=604800\r\nVary: Accept-Encoding\r\n\r\n"
static char value[4200], chunks[12000], whole[70000], work[70000]; static size_t nvalue, nchunks, nwhole;
static volatile long sink;
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return (double)t.tv_sec * 1e9 + (double)t.tv_nsec; }
static int cmp(const void *a, const void *b) { double x = *(const double *)a, y = *(const double *)b; return (x > y) - (x < y); }
static long request(const char *s, size_t n) { const char *m, *p; size_t ml, pl, k = 100; int v; static struct phr_header h[100]; return phr_parse_request(s, n, &m, &ml, &p, &pl, &v, h, &k, 0); }
static long decode(const char *s, size_t n) { struct phr_chunked_decoder d = {0}; memcpy(work, s, n); return phr_decode_chunked(&d, work, &n); }
static long once(int w)
{
	switch (w) {
	case 0: return request(SMALL, sizeof SMALL - 1);
	case 1: return request(MIDDLE, sizeof MIDDLE - 1);
	case 2: return request(LONG, sizeof LONG - 1);
	case 3: { const char *m; size_t ml, k = 100; int v, st; static struct phr_header h[100]; return phr_parse_response(RESPONSE, sizeof RESPONSE - 1, &v, &st, &m, &ml, h, &k, 0); }
	case 4: return request(value, nvalue);
	case 5: return decode(chunks, nchunks);
	default: return decode(whole, nwhole);
	}
}
int main(void)
{
	static const char *const names[] = {"要求27バイト", "要求84バイト", "要求600バイト", "応答", "値1つ4000バイト", "塊64バイトが100個", "塊64KBが1個"};
	nvalue = (size_t)sprintf(value, "GET / HTTP/1.1\r\nCookie: %04000d\r\n\r\n", 1);
	for (int i = 0; i < 100; i++) nchunks += (size_t)sprintf(chunks + nchunks, "40\r\n%064d\r\n", i);
	nchunks += (size_t)sprintf(chunks + nchunks, "0\r\n");
	nwhole = (size_t)sprintf(whole, "10000\r\n"); memset(whole + nwhole, 'x', 65536); nwhole += 65536; nwhole += (size_t)sprintf(whole + nwhole, "\r\n0\r\n");
	for (int w = 0; w < 7; w++) {
		double t[15]; long n = 1; double z;
		for (;; n *= 2) { z = now(); for (long i = 0; i < n; i++) sink += once(w); if (now() - z > 1e6) break; }
		for (int k = 0; k < 15; k++) { z = now(); for (long i = 0; i < n; i++) sink += once(w); t[k] = (now() - z) / (double)n; }
		qsort(t, 15, sizeof *t, cmp);
		printf("%s\t%.2f\n", names[w], t[7]);
	}
}
