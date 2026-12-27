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
static void nl_fn_10(const unsigned nl_depth_10, const uint32_t nl_local_13, const uint8_t nl_local_14, const uint8_t nl_local_15, const uint8_t nl_local_16, uint32_t *const nl_local_17);

static void nl_fn_11(void)
{
    uint32_t nl_local_1 = ((uint32_t)UINTMAX_C(0));
    (void)nl_local_1;
    {
        uint32_t *const nl_local_2 = &nl_local_1;
        (void)nl_local_2;
        const uint32_t nl_actual_7_0 = ((uint32_t)UINTMAX_C(27));
        const uint8_t nl_actual_7_1 = 0;
        const uint8_t nl_actual_7_2 = 1;
        const uint8_t nl_actual_7_3 = 2;
        uint32_t *const nl_actual_7_4 = nl_local_2;
        nl_fn_10(nl_depth_10 + 1, nl_actual_7_0, nl_actual_7_1, nl_actual_7_2, nl_actual_7_3, nl_actual_7_4);
    }
    const uint32_t nl_int_16_0 = nl_local_1;
    const uint32_t nl_int_16_1 = ((uint32_t)UINTMAX_C(134217727));
    const _Bool nl_binary_16 = (_Bool)((uintmax_t)nl_int_16_0 == (uintmax_t)nl_int_16_1);
    if (!(nl_binary_16)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

static void nl_fn_10(const unsigned nl_depth_10, const uint32_t nl_local_13, const uint8_t nl_local_14, const uint8_t nl_local_15, const uint8_t nl_local_16, uint32_t *const nl_local_17)
{
    (void)nl_local_13;
    (void)nl_local_14;
    (void)nl_local_15;
    (void)nl_local_16;
    (void)nl_local_17;
    if (nl_depth_10 > NEWLANG_RECURSION_LIMIT)
        nl_recursion_limit();
    const uint32_t nl_int_4_0 = nl_local_13;
    const uint32_t nl_int_4_1 = ((uint32_t)UINTMAX_C(0));
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
    if (nl_binary_4) {
        return;
    } else {
    }
    const uint32_t nl_int_12_0 = nl_local_13;
    const uint32_t nl_int_12_1 = ((uint32_t)UINTMAX_C(1));
    const uint32_t nl_binary_12 = (uint32_t)((uintmax_t)nl_int_12_0 - (uintmax_t)nl_int_12_1);
    const uint32_t nl_actual_9_0 = nl_binary_12;
    const uint8_t nl_actual_9_1 = nl_local_14;
    const uint8_t nl_actual_9_2 = nl_local_16;
    const uint8_t nl_actual_9_3 = nl_local_15;
    uint32_t *const nl_actual_9_4 = nl_local_17;
    nl_fn_10(nl_depth_10 + 1, nl_actual_9_0, nl_actual_9_1, nl_actual_9_2, nl_actual_9_3, nl_actual_9_4);
    const uint32_t nl_read_21 = *nl_local_17;
    const uint32_t nl_int_23_0 = nl_read_21;
    const uint32_t nl_int_23_1 = ((uint32_t)UINTMAX_C(1));
    const uint32_t nl_binary_23 = (uint32_t)((uintmax_t)nl_int_23_0 + (uintmax_t)nl_int_23_1);
    const uint32_t nl_incoming_18 = nl_binary_23;
    *nl_local_17 = nl_incoming_18;
    const uint32_t nl_int_28_0 = nl_local_13;
    const uint32_t nl_int_28_1 = ((uint32_t)UINTMAX_C(1));
    const uint32_t nl_binary_28 = (uint32_t)((uintmax_t)nl_int_28_0 - (uintmax_t)nl_int_28_1);
    const uint32_t nl_actual_25_0 = nl_binary_28;
    const uint8_t nl_actual_25_1 = nl_local_16;
    const uint8_t nl_actual_25_2 = nl_local_15;
    const uint8_t nl_actual_25_3 = nl_local_14;
    uint32_t *const nl_actual_25_4 = nl_local_17;
    nl_fn_10(nl_depth_10 + 1, nl_actual_25_0, nl_actual_25_1, nl_actual_25_2, nl_actual_25_3, nl_actual_25_4);
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
