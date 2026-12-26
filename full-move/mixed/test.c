#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <stdint.h>
#include <stddef.h>
struct words { uint32_t count; uint32_t longest; };
size_t squeeze(uint8_t *to, const uint8_t *p, struct words *w);
size_t squeeze_pk(size_t to, size_t from, size_t w);
size_t squeeze_down(size_t to, size_t from, size_t w);
size_t squeeze_sp(uint8_t *, size_t, const uint8_t *, size_t, uint32_t *, uint32_t *);
size_t squeeze_up(uint8_t *, size_t, const uint8_t *, size_t, uint32_t *, uint32_t *);
static uint8_t in[1 << 16], out[1 << 17], want[1 << 17];
static size_t run(int v, size_t n, struct words *w)
{
	switch (v) {
	case 0: return squeeze(out, in, w);
	case 1: return squeeze_pk((size_t)out, (size_t)in, (size_t)w);
	case 2: return squeeze_down((size_t)out, (size_t)in, (size_t)w);
	case 3: return squeeze_up(out, n + 2, in, n + 1, &w->count, &w->longest);
	default: return squeeze_sp(out, n + 2, in, n + 1, &w->count, &w->longest);
	}
}
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec * 1e-9; }
static int cmp(const void *a, const void *b) { double x = *(double *)a - *(double *)b; return (x > 0) - (x < 0); }
int main(int c, char **v)
{
	if (c > 1) { /* in place: C allows it here, since out never passes in */
		strcpy((char *)out, "ab cd");
		struct words w = {0};
		if (v[1][0] == 'c') squeeze(out, out, &w);
		else squeeze_down((size_t)out, (size_t)out, (size_t)&w);
		printf("in place: %s\n", out);
		return 0;
	}
	srand(1);
	for (int k = 0; k < 20000; k++) {
		size_t n = rand() % 40, r = 0;
		struct words x = {0};
		for (size_t i = 0; i < n; i++) in[i] = "ab  c"[rand() % 5];
		in[n] = 0;
		for (int m = 0; m < 5; m++) {
			struct words y = {0};
			size_t s = run(m, n, &y);
			if (!m) { r = s; x = y; memcpy(want, out, r + 1); }
			assert(r == s && !memcmp(want, out, r + 1) && !memcmp(&x, &y, sizeof x));
		}
	}
	for (size_t i = 0; i < sizeof in - 1; i++) in[i] = "abcdefg "[rand() % 8];
	double t[5][15];
	for (int k = 0; k < 15; k++)
		for (int m = 0; m < 5; m++) {
			struct words w = {0};
			double s = now();
			for (int j = 0; j < 200; j++) run(m, sizeof in - 1, &w);
			t[m][k] = now() - s;
		}
	for (int m = 0; m < 5; m++) qsort(t[m], 15, sizeof(double), cmp);
	printf("agree; to C: literal %.2f, one moved to spans %.2f, one left literal %.2f, spans %.2f\n",
	       t[1][7] / t[0][7], t[2][7] / t[0][7], t[3][7] / t[0][7], t[4][7] / t[0][7]);
}
