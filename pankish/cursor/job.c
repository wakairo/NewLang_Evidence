/* The job in C, and the comparison: "12, 345 ,6" -> the sum, -1 if the text is something else. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "cursor.h"
#include "a.h"
#include "b.h"
#include "c.h"
#include "d.h"
static int64_t sum_0(const uint8_t *b, size_t n)
{
	const uint8_t *p = b, *e = b + n;
	for (int64_t total = 0;;) {
		while (p < e && *p == ' ') p++;
		const uint8_t *from = p;
		uint32_t v = 0;
		for (; p < e && *p >= '0' && *p <= '9'; p++) { if (v > 1000000) return -1; v = v * 10 + (*p - '0'); }
		if (p == from || total > 1000000000000) return -1;
		total += v;
		while (p < e && *p == ' ') p++;
		if (p == e) return total;
		if (*p++ != ',') return -1;
	}
}
static int64_t sum_b(const uint8_t *b, size_t n) { struct cursor c = cursor_of(b, n); return sum_b_pk(&c); }
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec * 1e-9; }
static int cmp(const void *a, const void *b) { double d = *(double *)a - *(double *)b; return (d > 0) - (d < 0); }
int main(void)
{
	int64_t (*f[])(const uint8_t *, size_t) = {sum_0, sum_a, sum_b, sum_c, sum_d};
	const char *name[] = {"C", "A place beside the input", "B struct of C", "C owns the input", "D cut and pass"};
	long good = 0, bad = 0;
	srand(1);
	for (int i = 0; i < 300000; i++) {
		size_t n = rand() % 24;
		uint8_t *b = malloc(n + 1);
		for (size_t k = 0; k < n; k++) b[k] = "0123456789  ,,,x"[rand() % (rand() % 8 ? 14 : 16)];
		int64_t want = sum_0(b, n);
		for (int v = 1; v < 5; v++) if (f[v](b, n) != want) { printf("DIFFER %s '%.*s'\n", name[v], (int)n, b); return 1; }
		if (want < 0) bad++; else good++;
		free(b);
	}
	printf("agree on %ld sums and %ld wrong texts\n", good, bad);
	static uint8_t t[1 << 16];
	size_t n = 0;
	while (n < sizeof t - 16) n += sprintf((char *)t + n, "%s%d", n ? " , " : "", rand() % 1000000);
	double s[5][21]; volatile int64_t sink;
	for (int k = 0; k < 21; k++) for (int v = 0; v < 5; v++) { double z = now(); for (int i = 0; i < 20; i++) sink = f[v](t, n); s[v][k] = now() - z; }
	for (int v = 0; v < 5; v++) qsort(s[v], 21, sizeof(double), cmp);
	for (int v = 0; v < 5; v++) printf("%s %.2f\n", name[v], s[v][10] / s[0][10]);
	(void)sink;
}
