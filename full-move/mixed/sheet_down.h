#include "../literal/mem.h"
void copy_word(uint8_t *to, size_t to_len, const uint8_t *from, size_t from_len);
static inline void copy_word_at(size_t to, size_t to_len, size_t from, size_t from_len)
{
	copy_word((uint8_t *)to, to_len, (const uint8_t *)from, from_len);
}
