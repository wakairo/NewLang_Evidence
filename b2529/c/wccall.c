#include <stdint.h>
#include <stdbool.h>
static uint8_t byte_class_value(const bool *isprint, const bool *isspace, uint32_t wide_char, bool single_byte)
{ if (single_byte && wide_char <= 255) return 1 + (isprint[wide_char] ? 2 : 0) + (isspace[wide_char] ? 0 : 4); return 0; }
#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>
size_t wc_run_call(const uint8_t *text, size_t n, const bool *isprint, const bool *isspace,
              size_t *lines, size_t *words, size_t *linepos, size_t *longest, bool *in_word)
{
  size_t i, l = 0, w = 0, pos = *linepos, top = *longest; bool in = *in_word;
  for (i = 0; i < n; i++)
    {
      uint8_t c = text[i];
      if (c >= 128) break;
      switch (c)
        {
        case '\n': l++; /* fall through */
        case '\r': case '\f': if (pos > top) top = pos; pos = 0; in = false; break;
        case '\t': pos += 8 - pos % 8; in = false; break;
        case ' ': pos++; /* fall through */
        case '\v': in = false; break;
        default:
          {
            uint8_t k = byte_class_value(isprint, isspace, c, true);
            pos += k % 4 >= 2;
            bool in2 = k >= 4;
            w += !in & in2;
            in = in2;
          }
        }
    }
  *lines = l; *words = w; *linepos = pos; *longest = top; *in_word = in;
  return i;
}
