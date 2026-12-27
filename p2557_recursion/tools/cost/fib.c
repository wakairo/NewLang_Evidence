#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#ifndef NEWLANG_RECURSION_LIMIT
#define NEWLANG_RECURSION_LIMIT 1000
#endif
static _Noreturn void nl_recursion_limit(void)
{
    fputs("NewLang: recursion limit reached\n", stderr);
    abort();
}
enum { nl_depth_10 = 0 };
static void nl_fn_11(void);
static uint32_t nl_fn_10(const unsigned nl_depth_10, const uint32_t nl_local_4);

static void nl_fn_11(void)
{
    const uint32_t nl_actual_2_0 = ((uint32_t)UINTMAX_C(40));
    const uint32_t nl_call_2 = nl_fn_10(nl_depth_10 + 1, nl_actual_2_0);
    const uint32_t nl_local_2 = nl_call_2;
    (void)nl_local_2;
    const uint32_t nl_int_8_0 = nl_local_2;
    const uint32_t nl_int_8_1 = ((uint32_t)UINTMAX_C(102334155));
    const _Bool nl_binary_8 = (_Bool)((uintmax_t)nl_int_8_0 == (uintmax_t)nl_int_8_1);
    if (!(nl_binary_8)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

static uint32_t nl_fn_10(const unsigned nl_depth_10, const uint32_t nl_local_4)
{
    (void)nl_local_4;
    if (nl_depth_10 > NEWLANG_RECURSION_LIMIT)
        nl_recursion_limit();
    const uint32_t nl_int_4_0 = nl_local_4;
    const uint32_t nl_int_4_1 = ((uint32_t)UINTMAX_C(0));
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
    if (nl_binary_4) {
        return ((uint32_t)UINTMAX_C(0));
    } else {
    }
    const uint32_t nl_int_11_0 = nl_local_4;
    const uint32_t nl_int_11_1 = ((uint32_t)UINTMAX_C(1));
    const _Bool nl_binary_11 = (_Bool)((uintmax_t)nl_int_11_0 == (uintmax_t)nl_int_11_1);
    if (nl_binary_11) {
        return ((uint32_t)UINTMAX_C(1));
    } else {
    }
    const uint32_t nl_int_19_0 = nl_local_4;
    const uint32_t nl_int_19_1 = ((uint32_t)UINTMAX_C(1));
    const uint32_t nl_binary_19 = (uint32_t)((uintmax_t)nl_int_19_0 - (uintmax_t)nl_int_19_1);
    const uint32_t nl_actual_16_0 = nl_binary_19;
    const uint32_t nl_call_16 = nl_fn_10(nl_depth_10 + 1, nl_actual_16_0);
    const uint32_t nl_local_6 = nl_call_16;
    (void)nl_local_6;
    const uint32_t nl_int_25_0 = nl_local_4;
    const uint32_t nl_int_25_1 = ((uint32_t)UINTMAX_C(2));
    const uint32_t nl_binary_25 = (uint32_t)((uintmax_t)nl_int_25_0 - (uintmax_t)nl_int_25_1);
    const uint32_t nl_actual_22_0 = nl_binary_25;
    const uint32_t nl_call_22 = nl_fn_10(nl_depth_10 + 1, nl_actual_22_0);
    const uint32_t nl_local_8 = nl_call_22;
    (void)nl_local_8;
    const uint32_t nl_int_30_0 = nl_local_6;
    const uint32_t nl_int_30_1 = nl_local_8;
    const uint32_t nl_binary_30 = (uint32_t)((uintmax_t)nl_int_30_0 + (uintmax_t)nl_int_30_1);
    return nl_binary_30;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
