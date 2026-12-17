#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static uint8_t nl_fn_10(const size_t nl_local_1);
static void nl_fn_12(const uint8_t nl_local_6, const uint8_t nl_local_7);
static void nl_fn_11(void);

static uint8_t nl_fn_10(const size_t nl_local_1)
{
    (void)nl_local_1;
    const _Bool nl_binary_4 = nl_local_1 == ((size_t)UINTMAX_C(0));
    uint8_t nl_if_value_1_5;
    if (nl_binary_4) {
        nl_if_value_1_5 = 8;
    } else {
        nl_if_value_1_5 = 244;
    }
    const uint8_t nl_local_2 = nl_if_value_1_5;
    (void)nl_local_2;
    const uint8_t nl_int_10_0 = nl_local_2;
    const uint8_t nl_int_10_1 = 244;
    const _Bool nl_binary_10 = (_Bool)((uintmax_t)nl_int_10_0 <= (uintmax_t)nl_int_10_1);
    if (!(nl_binary_10)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_15_0 = nl_local_2;
    const uint8_t nl_int_15_1 = 11;
    const uint8_t nl_binary_15 = (uint8_t)((uintmax_t)nl_int_15_0 + (uintmax_t)nl_int_15_1);
    const uint8_t nl_local_3 = nl_binary_15;
    (void)nl_local_3;
    const uint8_t nl_int_20_0 = nl_local_3;
    const uint8_t nl_int_20_1 = 19;
    const _Bool nl_binary_20 = (_Bool)((uintmax_t)nl_int_20_0 >= (uintmax_t)nl_int_20_1);
    if (!(nl_binary_20)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_local_4 = nl_local_3;
    (void)nl_local_4;
    const uint8_t nl_int_28_0 = nl_local_4;
    const uint8_t nl_int_28_1 = 19;
    const uint8_t nl_binary_28 = (uint8_t)((uintmax_t)nl_int_28_0 - (uintmax_t)nl_int_28_1);
    return nl_binary_28;
}

static void nl_fn_12(const uint8_t nl_local_6, const uint8_t nl_local_7)
{
    (void)nl_local_6;
    (void)nl_local_7;
    const uint8_t nl_int_4_0 = nl_local_6;
    const uint8_t nl_int_4_1 = nl_local_7;
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
    if (nl_binary_4) {
    } else {
        for (;;) {
            continue;
        }
    }
    return;
}

static void nl_fn_11(void)
{
    const size_t nl_actual_2_0 = ((size_t)UINTMAX_C(0));
    const uint8_t nl_call_2 = nl_fn_10(nl_actual_2_0);
    const uint8_t nl_local_5 = nl_call_2;
    (void)nl_local_5;
    const uint8_t nl_actual_6_0 = nl_local_5;
    const uint8_t nl_actual_6_1 = 0;
    nl_fn_12(nl_actual_6_0, nl_actual_6_1);
    const size_t nl_actual_10_0 = ((size_t)UINTMAX_C(1));
    const uint8_t nl_call_10 = nl_fn_10(nl_actual_10_0);
    const uint8_t nl_local_12 = nl_call_10;
    (void)nl_local_12;
    const uint8_t nl_actual_14_0 = nl_local_12;
    const uint8_t nl_actual_14_1 = 236;
    nl_fn_12(nl_actual_14_0, nl_actual_14_1);
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
