/* The two entries of jsmn.h, from C to the Pank library. The tokens are taken
 * apart into four arrays, because Pank cannot take an array of a struct from C.
 * Only tokens in use are read: a caller of jsmn need not initialise the rest. */
#include <stdint.h>
#include <stdlib.h>
#define JSMN_HEADER
#include "orig.h"
#include "pank.h"
void jsmn_init(jsmn_parser *p) { *p = (jsmn_parser){0}; jsmn_init_pk(&p->pos, &p->toknext, &p->toksuper); }
int jsmn_parse(jsmn_parser *p, const char *js, const size_t len, jsmntok_t *t, const unsigned int n)
{
	const uint8_t *s = (const uint8_t *)(js ? js : "");
	if (!t)
		return jsmn_count_pk(&p->pos, &p->toknext, &p->toksuper, s, len);
	uint32_t *k = malloc((n + 1) * sizeof *k);
	int32_t *a = malloc((n + 1) * 3 * sizeof *a), *b = a + n + 1, *c = b + n + 1;
	if (!k || !a)
		abort();
	for (unsigned i = 0; i < n; i++) {
		jsmntok_t x = i < p->toknext ? t[i] : (jsmntok_t){0};
		k[i] = x.type; a[i] = x.start; b[i] = x.end; c[i] = x.size;
	}
	int r = jsmn_parse_pk(&p->pos, &p->toknext, &p->toksuper, s, len, k, n, a, n, b, n, c, n);
	for (unsigned i = 0; i < n && i < p->toknext; i++) { t[i].type = k[i]; t[i].start = a[i]; t[i].end = b[i]; t[i].size = c[i]; }
	free(k); free(a);
	return r;
}
