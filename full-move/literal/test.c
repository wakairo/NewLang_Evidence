#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "out_l.h"
#include "out_s.h"
struct words { uint32_t count; uint32_t longest; };
size_t squeeze(uint8_t *to, const uint8_t *p, struct words *w);
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec * 1e-9; }
static int cmp(const void *a, const void *b) { double x = *(double *)a - *(double *)b; return (x > 0) - (x < 0); }
int main(void)
{
	static uint8_t in[1 << 16], a[1 << 17], b[1 << 17], c[1 << 17];
	srand(1);
	for (int k = 0; k < 20000; k++) {
		size_t n = rand() % 40;
		struct words x = {0}, y = {0}, z = {0};
		for (size_t i = 0; i < n; i++) in[i] = "ab  c"[rand() % 5];
		in[n] = 0;
		size_t r = squeeze(a, in, &x), s = squeeze_pk((size_t)b, (size_t)in, (size_t)&y);
		size_t t = squeeze_sp(c, n + 2, in, n + 1, &z.count, &z.longest);
		assert(r == s && r == t && !memcmp(a, b, r + 1) && !memcmp(a, c, r + 1));
		assert(!memcmp(&x, &y, sizeof x) && !memcmp(&x, &z, sizeof x));
	}
	for (size_t i = 0; i < sizeof in - 1; i++) in[i] = "abcdefg "[rand() % 8];
	double t[3][11];
	for (int k = 0; k < 11; k++)
		for (int v = 0; v < 3; v++) {
			struct words w = {0};
			double s = now();
			for (int j = 0; j < 200; j++)
				if (v == 0) squeeze(a, in, &w);
				else if (v == 1) squeeze_pk((size_t)b, (size_t)in, (size_t)&w);
				else squeeze_sp(c, sizeof c, in, sizeof in, &w.count, &w.longest);
			t[v][k] = now() - s;
		}
	for (int v = 0; v < 3; v++) qsort(t[v], 11, sizeof(double), cmp);
	printf("20000 inputs agree; time to C: literal %.2f, spans %.2f\n", t[1][5] / t[0][5], t[2][5] / t[0][5]);
}
