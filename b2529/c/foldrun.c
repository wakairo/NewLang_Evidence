#include <stdint.h>
#include <stddef.h>
size_t fold_run(const uint8_t *text, size_t n, size_t *column, size_t width)
{
  size_t i, at = *column;
  for (i = 0; i < n; i++)
    {
      uint8_t c = text[i];
      if (c >= 128 || c < 14 || at >= width) break;
      at++;
    }
  *column = at;
  return i;
}
