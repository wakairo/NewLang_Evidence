/* What the change of upstream repairs, and random strings.
 * usage: bound prefix | bound SEED COUNT */
#include <locale.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "mbsalign.h"
static unsigned long state;
static unsigned rnd(unsigned n) { state = state * 6364136223846793005UL + 1442695040888963407UL; return (unsigned)(state >> 33) % n; }
static unsigned long hash = 5381;
static void add(const char *p, size_t n) { while (n--) hash = hash * 33 + (unsigned char)*p++; }
int main(int argc, char **argv)
{
	size_t width = 0, bytes = 0;
	if (argc < 2 || !setlocale(LC_ALL, "C.UTF-8")) return 2;
	if (argc == 2) {
		/* 3 bytes that end in the middle of a character of 2 cells */
		printf("%zu cells of \"ab\" and 1 byte of 3\n", mbs_nwidth("ab\xe4\xba\xac" "cd", 3));
		return 0;
	}
	state = strtoul(argv[1], NULL, 10);
	for (long k = atol(argv[2]); k > 0; --k) {
		static const char *const parts[] = { "a", "\\x", "\\", "\n", "\t", "\033[31m", "\033(", "\033[", "\033", "\xe4\xba\xac", "\xe4\xba", "\xf0\x9f\x98\x80",
			"\xf0\x9f\x98", "\xc3\xa9", "\xc3", "\xff", "\xcc\x8c", "\xc2\x83", "\x7f", "x", " ", "\x80" };
		char s[80] = "", w[20];
		size_t n = 0;
		for (unsigned i = rnd(9); i; --i) {
			const char *p = parts[rnd(sizeof(parts) / sizeof(*parts))];
			memcpy(s + n, p, strlen(p) + 1); n += strlen(p);
		}
		char *t = malloc(n + 1); memcpy(t, s, n + 1);
		size_t cut = n ? 1 + rnd((unsigned)n) : 0;
		if (n) {
			width = mbs_nwidth(t, cut); add((char *)&width, sizeof(width));
			width = mbs_safe_nwidth(t, cut, &bytes); add((char *)&width, sizeof(width)); add((char *)&bytes, sizeof(bytes));
		}
		for (int all = 0; all < 2; ++all) {
			size_t size = 1 + rnd(40);
			char *b = malloc(size), *r;
			strcpy(w, rnd(2) ? "\n" : "a \\");
			width = 0;
			r = all ? mbs_safe_encode_to_buffer(t, &width, b, size, rnd(2) ? w : NULL) : mbs_invalid_encode_to_buffer(t, &width, b, size);
			if (r) { add(b, strlen(b) + 1); add((char *)&width, sizeof(width)); if (getenv("SAY")) printf("%d %zu %zu [%s]\n", all, size, width, b); }
			free(b);
		}
		free(t);
	}
	printf("%lx\n", hash);
	return 0;
}
