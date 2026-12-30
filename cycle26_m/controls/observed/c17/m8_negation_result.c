#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
static uint8_t nl_fn_11(const uint8_t nl_local_2);
static void nl_fn_10(void);

static uint8_t nl_fn_11(const uint8_t nl_local_2)
{
    (void)nl_local_2;
    return nl_local_2;
}

static void nl_fn_10(void)
{
    const uint8_t nl_binary_3 = (uint8_t)(UINTMAX_C(0) - (uintmax_t)((uint8_t)UINTMAX_C(1)));
    const uint8_t nl_local_1 = nl_binary_3;
    (void)nl_local_1;
    const uint8_t nl_actual_6_0 = nl_local_1;
    const uint8_t nl_call_6 = nl_fn_11(nl_actual_6_0);
    const uint8_t nl_local_3 = nl_call_6;
    (void)nl_local_3;
    const uint8_t nl_int_12_0 = nl_local_3;
    const uint8_t nl_int_12_1 = ((uint8_t)UINTMAX_C(255));
    const _Bool nl_binary_12 = (_Bool)((uintmax_t)nl_int_12_0 == (uintmax_t)nl_int_12_1);
    if (nl_binary_12) {
    } else {
        if (!(((_Bool)0))) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
    }
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
