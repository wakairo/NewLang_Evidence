/* A version against the original (without its path for SSE4.2): on made messages, on
 * their beginnings with and without last_len, with few headers, with one character
 * changed, and with every character as a name. What must agree: the result,
 * num_headers, the headers up to it, and every other output (E1, E2 of T1).
 * Then the chunked decoder, on whole texts and in pieces. */
#include <assert.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "picohttpparser.h"
int c_request(const char *, size_t, const char **, size_t *, const char **, size_t *, int *, struct phr_header *, size_t *, size_t);
int c_response(const char *, size_t, int *, int *, const char **, size_t *, struct phr_header *, size_t *, size_t);
int c_headers(const char *, size_t, struct phr_header *, size_t *, size_t);
ssize_t c_chunked(struct phr_chunked_decoder *, char *, size_t *);
static char s[4096];
static size_t n;
static long runs, good, part, bad;
static void put(const char *x) { size_t k = strlen(x); assert(n + k < sizeof s); memcpy(s + n, x, k); n += k; }
#define PICK(...) put((const char *[]){__VA_ARGS__}[rand() % (sizeof((const char *[]){__VA_ARGS__}) / sizeof(char *))])
static void eol(void) { PICK("\r\n", "\r\n", "\r\n", "\n"); }
static void headers(void)
{
	for (int k = rand() % 7; k > 0; k--) {
		PICK("Host: example.com", "Cookie: ", "User-Agent:\tx/1.0 (a; b)", "foo: b", "  \tc", "X_y~|`^: \xe3\x81\x82 \t ", "A:1", "Accept: text/html, */*  ");
		eol();
	}
	eol();
}
static void show(const char *what) { printf("DIFFER %s: ", what); for (size_t i = 0; i < n; i++) printf(s[i] >= 32 && s[i] < 127 ? "%c" : "\\%03o", (unsigned char)s[i]); puts(""); exit(1); }
static void one(int kind, size_t len, size_t last, size_t max)
{
	struct phr_header h[2][8];
	const char *m[2] = {s, s}, *p[2] = {s, s};
	size_t ml[2] = {7, 7}, pl[2] = {7, 7}, k[2] = {max, max};
	int minor[2] = {5, 5}, st[2] = {5, 5}, r[2];
	memset(h, 0x5a, sizeof h);
	for (int v = 0; v < 2; v++)
		r[v] = kind == 0 ? (v ? phr_parse_request : c_request)(s, len, &m[v], &ml[v], &p[v], &pl[v], &minor[v], h[v], &k[v], last)
		     : kind == 1 ? (v ? phr_parse_response : c_response)(s, len, &minor[v], &st[v], &m[v], &ml[v], h[v], &k[v], last)
		                 : (v ? phr_parse_headers : c_headers)(s, len, h[v], &k[v], last);
	if (r[0] != r[1] || k[0] != k[1] || m[0] != m[1] || ml[0] != ml[1] || p[0] != p[1] || pl[0] != pl[1] || minor[0] != minor[1] || st[0] != st[1] || memcmp(h[0], h[1], k[0] * sizeof h[0][0])) {
		printf("kind %d len %zu last %zu max %zu: %d %d, %zu %zu headers\n", kind, len, last, max, r[0], r[1], k[0], k[1]);
		show("parse");
	}
	runs++; good += r[0] >= 0; part += r[0] == -2; bad += r[0] == -1;
}
static void chunked(int trailer, int pieces)
{
	static char b[2][4096];
	struct phr_chunked_decoder d[2] = {{0}};
	size_t end[2] = {0, 0};
	d[0].consume_trailer = d[1].consume_trailer = trailer;
	for (size_t from = 0; from < n || !from;) {
		size_t k = pieces ? 1 + rand() % 9 : n;
		if (k > n - from) k = n - from;
		ssize_t r[2];
		for (int v = 0; v < 2; v++) {
			size_t z = k;
			memcpy(b[v] + end[v], s + from, k);
			r[v] = (v ? phr_decode_chunked : c_chunked)(&d[v], b[v] + end[v], &z);
			end[v] += z;
		}
		runs++; good += r[0] >= 0; part += r[0] == -2; bad += r[0] == -1;
		size_t tail = r[0] > 0 ? r[0] : 0;
		if (r[0] != r[1] || end[0] != end[1] || memcmp(&d[0], &d[1], offsetof(struct phr_chunked_decoder, _state) + 1) || memcmp(b[0], b[1], end[0] + tail)) { printf("%zd %zd %zu %zu\n", r[0], r[1], end[0], end[1]); show("chunked"); }
		if (r[0] != -2) return;
		from += k;
		if (!k) return;
	}
}
int main(void)
{
	srand(1);
	for (int i = 0; i < 20000; i++) {
		int kind = i % 3;
		n = 0;
		if (kind == 0) { PICK("", "", "", "\r\n", "\n"); PICK("GET", "POST", "M-SEARCH"); PICK(" ", " ", "  "); PICK("/", "/a?b=c%20d", "*", "/\xe3\x81\x82"); PICK(" ", " ", "   "); PICK("HTTP/1.0", "HTTP/1.1"); eol(); }
		if (kind == 1) { PICK("HTTP/1.0", "HTTP/1.1"); PICK(" ", " ", "  "); PICK("200", "404", "500"); PICK("", " ", " OK", "   Not Found"); eol(); }
		headers();
		size_t whole = n;
		put("rest");
		one(kind, n, 0, 8);
		one(kind, whole, 0, rand() % 8);
		for (int j = 0; j < 8; j++) { size_t l = rand() % (whole + 1); one(kind, l, 0, 8); one(kind, whole, l, 8); one(kind, l, l ? rand() % l : 0, 8); }
		for (int j = 0; j < 8; j++) { size_t at = rand() % whole; char was = s[at]; s[at] = rand() % 2 ? rand() : " \t\r\n:a"[rand() % 6]; one(kind, whole, 0, 8); s[at] = was; }
	}
	for (int c = 0; c < 256; c++) for (int kind = 0; kind < 3; kind += 2) {
		n = 0; if (kind == 0) put("GET / HTTP/1.0\r\n"); put("a"); s[n++] = (char)c; put(": 1\r\n\r\n"); one(kind, n, 0, 8);
		n = 0; put("a"); s[n++] = (char)c; put(" / HTTP/1.0\r\n\r\n"); one(0, n, 0, 8);
		n = 0; put("GET /"); s[n++] = (char)c; put(" HTTP/1.0\r\n\r\n"); one(0, n, 0, 8);
		n = 0; put("a: "); s[n++] = (char)c; put("b\r\n\r\n"); one(2, n, 0, 8);
	}
	printf("agree: %ld parses (%ld whole, %ld to go on, %ld wrong)", runs, good, part, bad);
	runs = good = part = bad = 0;
	for (int i = 0; i < 20000; i++) {
		n = 0;
		for (int k = rand() % 5; k > 0; k--) {
			static const char *const t[] = {"5%s\r\nhello\r\n", "b%s\r\nhello world\r\n", "0010%s\r\n0123456789abcdef\r\n", "C%s\nab\r\ncd\r\nef\r\n\n", "1%s\r\nz\r\n"};
			char l[64]; snprintf(l, sizeof l, t[rand() % 5], rand() % 3 ? "" : " ; name=val"); put(l);
		}
		put("0"); eol();
		if (rand() % 2) { PICK("", "a: b\r\n", "a: b\r\nc: d\n"); eol(); }
		PICK("", "GET / HTTP/1.1\r\n");
		if (rand() % 4 == 0) s[rand() % n] = "\r\nxg0;"[rand() % 6];
		for (int j = 0; j < 2; j++) { chunked(j, 0); chunked(j, 1); chunked(j, 1); }
	}
	printf("; %ld decodes (%ld whole, %ld to go on, %ld wrong)\n", runs, good, part, bad);
}
