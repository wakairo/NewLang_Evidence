#include <stdint.h>
#include <stddef.h>
size_t adjust_column_core(size_t *last, size_t column, uint8_t kind, size_t width)
{
  if (column > 9223372036854775807u) return column;
  if (width > 2) return column;
  if (kind == 8) { size_t w = *last; return w < column ? column - w : 0; }
  if (kind == 13) return 0;
  if (kind == 9) { *last = 1; return column + 8 - column % 8; }
  *last = width; return column + width;
}
