/* The Pank library against the original C, on generated JSON, on its beginnings
 * (as in test_partial_string) and with too few tokens (as in test_array_nomem).
 * Then the time of both on one document of 4 KB (without parent links, jsmn takes n * n time). */
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#define JSMN_STATIC
#define jsmn_init c_init
#define jsmn_parse c_parse
#include "orig.h"
#undef jsmn_init
#undef jsmn_parse
void jsmn_init(jsmn_parser *);
int jsmn_parse(jsmn_parser *, const char *, const size_t, jsmntok_t *, const unsigned int);
static char s[1 << 22];
static size_t n;
static void put(const char *x) { size_t k = strlen(x); memcpy(s + n, x, k); n += k; }
static void space(void) { put((const char *[]){"", "", " ", "\n\t", "\r\n"}[rand() % 5]); }
static void string(void) { put((const char *[]){"\"\"", "\"a\"", "\"key 1\"", "\"a\\n\\\"b\\/\"", "\"\\u00e9x\"", "\"{[,:]}\"", "\"\xc3\xa9\""}[rand() % 7]); }
static void value(int deep)
{
	int k = rand() % (deep ? 6 : 4), m = rand() % 5;
	space();
	if (k < 2) string();
	else if (k < 4) put((const char *[]){"0", "-12.5e3", "true", "false", "null", "1234567"}[rand() % 6]);
	else {
		put(k == 4 ? "{" : "[");
		for (int i = 0; i < m; i++) {
			if (i) put(",");
			if (k == 4) { space(); string(); space(); put(":"); }
			value(deep - 1);
		}
		space();
		put(k == 4 ? "}" : "]");
	}
	space();
}
#define TOK (1 << 20)
static jsmntok_t a[TOK], b[TOK];
static long runs, ok, part, nomem;
static void one(size_t len, unsigned toks, int count)
{
	jsmn_parser p, q;
	c_init(&p); jsmn_init(&q);
	size_t bytes = (toks < 400 ? toks : 400) * sizeof a[0];
	memset(a, 0, bytes); memset(b, 0, bytes);
	int x = c_parse(&p, s, len, count ? NULL : a, toks), y = jsmn_parse(&q, s, len, count ? NULL : b, toks);
	if (x != y || memcmp(&p, &q, sizeof p) || memcmp(a, b, bytes)) { printf("DIFFER %d %d: %.*s\n", x, y, (int)len, s); exit(1); }
	runs++; ok += x >= 0; part += x == JSMN_ERROR_PART; nomem += x == JSMN_ERROR_NOMEM;
	if (count) return;
	/* Go on with the whole text and more tokens, as a caller may. */
	if (x < 0) {
		x = c_parse(&p, s, n, a, 400), y = jsmn_parse(&q, s, n, b, 400);
		if (x != y || memcmp(&p, &q, sizeof p)) { printf("DIFFER again %d %d: %.*s\n", x, y, (int)n, s); exit(1); }
	}
}
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec * 1e-9; }
static int cmp(const void *x, const void *y) { double d = *(double *)x - *(double *)y; return (d > 0) - (d < 0); }
int main(int argc, char **argv)
{
	srand(1);
	for (int k = 0; k < 6000; k++) {
		do { n = 0; value(4); } while (n > 600);
		s[n] = 0;
		one(n, 400, 0); one(n, 0, 1);
		for (int j = 0; j < 12; j++) one(rand() % (n + 1), 400, 0);
		for (int j = 0; j < 4; j++) one(n, rand() % 12, 0);
	}
	printf("agree: %ld runs (%ld parsed, %ld cut short, %ld too few tokens)", runs, ok, part, nomem);
	if (argc > 1) { puts(""); return 0; }
	n = 0; put("[");
	while (n < 4000) { if (n > 1) put(","); value(5); }
	put("]"); s[n] = 0;
	jsmn_parser q; c_init(&q);
	unsigned need = c_parse(&q, s, n, NULL, 0); /* not a token more, so that a copy is no larger */
	double t[2][15];
	for (int k = 0; k < 15; k++) for (int v = 0; v < 2; v++) {
		jsmn_parser p; double z = now(); int r = 0;
		for (int j = 0; j < 100; j++)
		if (v) { jsmn_init(&p); r = jsmn_parse(&p, s, n, b, need); } else { c_init(&p); r = c_parse(&p, s, n, a, need); }
		assert(r > 0); t[v][k] = now() - z;
	}
	for (int v = 0; v < 2; v++) qsort(t[v], 15, sizeof(double), cmp);
	printf("; time to C %.2f (C %.0f MB/s)\n", t[1][7] / t[0][7], 100.0 * n / t[0][7] / 1e6);
}
