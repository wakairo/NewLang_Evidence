/* Generated from c133.nl. Change that file, not this one.
 * newlangc 0.1.0 (P0 bootstrap), sources sha256:cd890b23cc2bae621e33685e69e72c13b61344258914416d76f04501a44dc4de
 * --emit-c-library --contracts=check */
#include "c133.h"

#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
static _Bool nl_fn_10(const uint32_t nl_local_2);

static _Bool nl_fn_10(const uint32_t nl_local_2)
{
    (void)nl_local_2;
    const uint32_t nl_int_4_0 = nl_local_2;
    const uint32_t nl_int_4_1 = ((uint32_t)UINTMAX_C(4294967294));
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 < (uintmax_t)nl_int_4_1);
    return nl_binary_4;
}


bool is_char(uint32_t nl_a0)
{
    return nl_fn_10(nl_a0);
}
