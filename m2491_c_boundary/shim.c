#define main pank_unit_main
#include "libm.c"
#undef main
#include <stdbool.h>
#include <stdlib.h>
bool pank_find(const uint8_t *s, size_t s_len, uint8_t x);
bool pank_find(const uint8_t *s, size_t s_len, uint8_t x)
{
    if (s == NULL && s_len != 0) abort();
    const nl_read_span_type_6 v = {s, s_len};
    return nl_fn_10(v, x);
}
