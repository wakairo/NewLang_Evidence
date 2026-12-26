#include <stdint.h>
#include <stddef.h>
#include <string.h>
static size_t adjust_column_core(size_t *last, size_t column, uint8_t kind, size_t width)
{
  if (kind == 8) { size_t w = *last; return w < column ? column - w : 0; }
  if (kind == 13) return 0;
  if (kind == 9) { *last = 1; return column + 8 - column % 8; }
  *last = width; return column + width;
}
#include <stdint.h>
#include <stddef.h>
size_t fold_run_call(const uint8_t *text, size_t n, size_t *last, size_t *column, size_t width)
{
  size_t i, at = *column;
  for (i = 0; i < n; i++)
    {
      uint8_t c = text[i];
      if (c >= 128 || c < 14 || at >= width) break;
      at = adjust_column_core(last, at, 0, 1);
    }
  *column = at;
  return i;
}
