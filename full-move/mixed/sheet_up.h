#include "../literal/mem.h"
size_t skip_word_lit(size_t base, size_t from);
static inline size_t skip_word_of(const uint8_t *s, size_t len, size_t from)
{
	(void)len;
	return skip_word_lit((size_t)s, from);
}
