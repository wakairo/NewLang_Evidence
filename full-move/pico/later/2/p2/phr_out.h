/* The headers of the caller, for Pank. Pank gives places in the input, and these
 * write pointers. They touch only the array, one element at each call. */
#ifndef PHR_OUT_H
#define PHR_OUT_H
#include <stdbool.h>
#include <stddef.h>
#include "picohttpparser.h"
struct phr_out { struct phr_header *headers; const char *buf; };
static inline void phr_put_name(struct phr_out *to, size_t i, bool set, size_t at, size_t size)
{
	to->headers[i].name = set ? to->buf + at : NULL;
	to->headers[i].name_len = size;
}
static inline void phr_put_value(struct phr_out *to, size_t i, size_t at, size_t size)
{
	to->headers[i].value = to->buf + at;
	to->headers[i].value_len = size;
}
static inline void phr_put_header(struct phr_out *to, size_t i, bool named, size_t name, size_t name_len, size_t value, size_t value_len)
{
	to->headers[i] = (struct phr_header){named ? to->buf + name : NULL, name_len, to->buf + value, value_len};
}
#endif
