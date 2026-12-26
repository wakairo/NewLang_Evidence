/* The two entries of jsmn.h, from C to the Pank library. */
#include <stdint.h>
#define JSMN_HEADER
#include "orig.h"
#include "pank.h"
void jsmn_init(jsmn_parser *p) { jsmn_init_pk((size_t)p); }
int jsmn_parse(jsmn_parser *p, const char *js, const size_t len, jsmntok_t *t, const unsigned int n)
{
	return jsmn_parse_pk((size_t)p, (size_t)js, len, (size_t)t, n);
}
