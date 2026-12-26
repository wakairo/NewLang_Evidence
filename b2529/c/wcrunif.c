#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>
size_t wc_run(const uint8_t *text, size_t n, const bool *isprint, const bool *isspace,
              size_t *lines, size_t *words, size_t *linepos, size_t *longest, bool *in_word)
{
  size_t i, l = 0, w = 0, pos = *linepos, top = *longest; bool in = *in_word;
  for (i = 0; i < n; i++)
    {
      uint8_t c = text[i];
      if (c >= 128) break;
      if (pos > PTRDIFF_MAX) break;
      if (c == '\n') { l++; if (pos > top) top = pos; pos = 0; in = false; continue; }
      if (c == '\r') { if (pos > top) top = pos; pos = 0; in = false; continue; }
      if (c == '\f') { if (pos > top) top = pos; pos = 0; in = false; continue; }
      if (c == '\t') { pos += 8 - pos % 8; in = false; continue; }
      if (c == ' ') { pos++; in = false; continue; }
      if (c == '\v') { in = false; continue; }
      bool p = isprint[c], s = isspace[c];
      if (p) pos++;
      if (s) in = false;
      else if (in) in = true;
      else { w++; in = true; }
    }
  *lines = l; *words = w; *linepos = pos; *longest = top; *in_word = in;
  return i;
}
