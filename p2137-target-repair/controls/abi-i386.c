#include <stddef.h>
#include <stdint.h>
#include <limits.h>
_Static_assert(sizeof(size_t) == 4 && SIZE_MAX == UINT32_MAX, "i386 size_t");
_Static_assert(CHAR_BIT == 8 && UINT8_MAX == 255, "i386 u8");
