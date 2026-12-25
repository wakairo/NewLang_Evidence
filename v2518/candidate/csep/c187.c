#include <config.h>
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include "c187.h"
uint8_t blank_core(size_t *filled, size_t *reached, uint8_t *buf, size_t buf_len, const uint8_t *ch, size_t ch_len, size_t width, size_t next_tab, bool prev)
{
  size_t column = *reached + width; *reached = column;
  if (prev && column >= next_tab) return 1;
  size_t used = *filled; if (used > buf_len || ch_len > buf_len - used) return 3;
  memcpy (buf + used, ch, ch_len); *filled = used + ch_len; return 0;
}
