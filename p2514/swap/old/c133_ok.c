#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
static _Bool pank_is_char(const uint32_t nl_local_1);

static _Bool pank_is_char(const uint32_t nl_local_1)
{
    (void)nl_local_1;
    const uint32_t nl_int_4_0 = nl_local_1;
    const uint32_t nl_int_4_1 = ((uint32_t)UINTMAX_C(4294967294));
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 < (uintmax_t)nl_int_4_1);
    return nl_binary_4;
}


