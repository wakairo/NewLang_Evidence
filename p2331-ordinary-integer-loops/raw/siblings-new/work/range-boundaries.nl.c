#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_fn_15(const uint8_t nl_local_1);
static uint32_t nl_fn_13(const int16_t nl_local_3);
static int32_t nl_fn_14(const int16_t nl_local_9);
static uint64_t nl_fn_11(void);
static int64_t nl_fn_10(void);
static void nl_fn_12(void);

static size_t nl_fn_15(const uint8_t nl_local_1)
{
    (void)nl_local_1;
    const size_t nl_int_5_0 = (size_t)nl_local_1;
    const size_t nl_int_5_1 = ((size_t)UINTMAX_C(1));
    const size_t nl_binary_5 = (size_t)((uintmax_t)nl_int_5_0 + (uintmax_t)nl_int_5_1);
    return nl_binary_5;
}

static uint32_t nl_fn_13(const int16_t nl_local_3)
{
    (void)nl_local_3;
    const int16_t nl_int_4_0 = nl_local_3;
    const int16_t nl_int_4_1 = ((int16_t)UINTMAX_C(0));
    const _Bool nl_binary_4 = (_Bool)((intmax_t)nl_int_4_0 >= (intmax_t)nl_int_4_1);
    uint32_t nl_if_value_1_5;
    if (nl_binary_4) {
        const int16_t nl_int_4_0 = nl_local_3;
        const int16_t nl_int_4_1 = ((int16_t)UINTMAX_C(10));
        const _Bool nl_binary_4 = (_Bool)((intmax_t)nl_int_4_0 < (intmax_t)nl_int_4_1);
        uint32_t nl_if_value_2_5;
        if (nl_binary_4) {
            const uint32_t nl_int_5_0 = (uint32_t)nl_local_3;
            const uint32_t nl_int_5_1 = ((uint32_t)UINTMAX_C(4294967286));
            const uint32_t nl_binary_5 = (uint32_t)((uintmax_t)nl_int_5_0 + (uintmax_t)nl_int_5_1);
            nl_if_value_2_5 = nl_binary_5;
        } else {
            nl_if_value_2_5 = ((uint32_t)UINTMAX_C(0));
        }
        nl_if_value_1_5 = nl_if_value_2_5;
    } else {
        nl_if_value_1_5 = ((uint32_t)UINTMAX_C(0));
    }
    return nl_if_value_1_5;
}

static int32_t nl_fn_14(const int16_t nl_local_9)
{
    (void)nl_local_9;
    const int32_t nl_local_10 = (int32_t)nl_local_9;
    (void)nl_local_10;
    const int32_t nl_int_8_0 = nl_local_10;
    const int32_t nl_int_8_1 = ((int32_t)(-INTMAX_C(2147450879) - INTMAX_C(1)));
    const int32_t nl_binary_8 = (int32_t)((intmax_t)nl_int_8_0 + (intmax_t)nl_int_8_1);
    return nl_binary_8;
}

static uint64_t nl_fn_11(void)
{
    uint64_t nl_loop_value_3;
    uint64_t nl_loop_carry_3 = ((uint64_t)UINTMAX_C(18446744073709551614));
    for (;;) {
        const uint64_t nl_local_12 = nl_loop_carry_3;
        (void)nl_local_12;
        const uint64_t nl_int_4_0 = nl_local_12;
        const uint64_t nl_int_4_1 = ((uint64_t)UINTMAX_C(18446744073709551615));
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 < (uintmax_t)nl_int_4_1);
        if (nl_binary_4) {
            const uint64_t nl_int_4_0 = nl_local_12;
            const uint64_t nl_int_4_1 = ((uint64_t)UINTMAX_C(1));
            const uint64_t nl_binary_4 = (uint64_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
            const uint64_t nl_loop_next_5_0 = nl_binary_4;
            nl_loop_carry_3 = nl_loop_next_5_0;
            continue;
        } else {
            nl_loop_value_3 = nl_local_12;
            break;
        }
    }
    return nl_loop_value_3;
}

static int64_t nl_fn_10(void)
{
    int64_t nl_loop_value_3;
    int64_t nl_loop_carry_3 = ((int64_t)(-INTMAX_C(9223372036854775806) - INTMAX_C(1)));
    for (;;) {
        const int64_t nl_local_13 = nl_loop_carry_3;
        (void)nl_local_13;
        const int64_t nl_int_4_0 = nl_local_13;
        const int64_t nl_int_4_1 = ((int64_t)(-INTMAX_C(9223372036854775807) - INTMAX_C(1)));
        const _Bool nl_binary_4 = (_Bool)((intmax_t)nl_int_4_0 > (intmax_t)nl_int_4_1);
        if (nl_binary_4) {
            const int64_t nl_int_4_0 = nl_local_13;
            const int64_t nl_int_4_1 = ((int64_t)UINTMAX_C(1));
            const uintmax_t nl_bits_4 = ((uintmax_t)nl_int_4_0 - (uintmax_t)nl_int_4_1) & UINTMAX_C(18446744073709551615);
            const int64_t nl_binary_4 = (int64_t)(nl_bits_4 <= UINTMAX_C(9223372036854775807) ? (intmax_t)nl_bits_4 : -INTMAX_C(1) - (intmax_t)(UINTMAX_C(18446744073709551615) ^ nl_bits_4));
            const int64_t nl_loop_next_5_0 = nl_binary_4;
            nl_loop_carry_3 = nl_loop_next_5_0;
            continue;
        } else {
            nl_loop_value_3 = nl_local_13;
            break;
        }
    }
    return nl_loop_value_3;
}

static void nl_fn_12(void)
{
    const uint8_t nl_actual_2_0 = 255;
    const size_t nl_call_2 = nl_fn_15(nl_actual_2_0);
    const size_t nl_local_2 = nl_call_2;
    (void)nl_local_2;
    const _Bool nl_binary_8 = nl_local_2 == ((size_t)UINTMAX_C(256));
    if (!(nl_binary_8)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const int16_t nl_actual_11_0 = ((int16_t)UINTMAX_C(9));
    const uint32_t nl_call_11 = nl_fn_13(nl_actual_11_0);
    const uint32_t nl_local_4 = nl_call_11;
    (void)nl_local_4;
    const int16_t nl_actual_15_0 = ((int16_t)UINTMAX_C(10));
    const uint32_t nl_call_15 = nl_fn_13(nl_actual_15_0);
    const uint32_t nl_local_6 = nl_call_15;
    (void)nl_local_6;
    const int16_t nl_actual_19_0 = ((int16_t)(-INTMAX_C(0) - INTMAX_C(1)));
    const uint32_t nl_call_19 = nl_fn_13(nl_actual_19_0);
    const uint32_t nl_local_8 = nl_call_19;
    (void)nl_local_8;
    const uint32_t nl_int_25_0 = nl_local_4;
    const uint32_t nl_int_25_1 = ((uint32_t)UINTMAX_C(4294967295));
    const _Bool nl_binary_25 = (_Bool)((uintmax_t)nl_int_25_0 == (uintmax_t)nl_int_25_1);
    if (!(nl_binary_25)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint32_t nl_int_30_0 = nl_local_6;
    const uint32_t nl_int_30_1 = ((uint32_t)UINTMAX_C(0));
    const _Bool nl_binary_30 = (_Bool)((uintmax_t)nl_int_30_0 == (uintmax_t)nl_int_30_1);
    if (!(nl_binary_30)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint32_t nl_int_35_0 = nl_local_8;
    const uint32_t nl_int_35_1 = ((uint32_t)UINTMAX_C(0));
    const _Bool nl_binary_35 = (_Bool)((uintmax_t)nl_int_35_0 == (uintmax_t)nl_int_35_1);
    if (!(nl_binary_35)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const int16_t nl_actual_38_0 = ((int16_t)(-INTMAX_C(32767) - INTMAX_C(1)));
    const int32_t nl_call_38 = nl_fn_14(nl_actual_38_0);
    const int32_t nl_local_11 = nl_call_38;
    (void)nl_local_11;
    const int32_t nl_int_44_0 = nl_local_11;
    const int32_t nl_int_44_1 = ((int32_t)(-INTMAX_C(2147483647) - INTMAX_C(1)));
    const _Bool nl_binary_44 = (_Bool)((intmax_t)nl_int_44_0 == (intmax_t)nl_int_44_1);
    if (!(nl_binary_44)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint64_t nl_call_47 = nl_fn_11();
    const uint64_t nl_local_12 = nl_call_47;
    (void)nl_local_12;
    const int64_t nl_call_50 = nl_fn_10();
    const int64_t nl_local_13 = nl_call_50;
    (void)nl_local_13;
    const uint64_t nl_int_55_0 = nl_local_12;
    const uint64_t nl_int_55_1 = ((uint64_t)UINTMAX_C(18446744073709551615));
    const _Bool nl_binary_55 = (_Bool)((uintmax_t)nl_int_55_0 == (uintmax_t)nl_int_55_1);
    if (!(nl_binary_55)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const int64_t nl_int_60_0 = nl_local_13;
    const int64_t nl_int_60_1 = ((int64_t)(-INTMAX_C(9223372036854775807) - INTMAX_C(1)));
    const _Bool nl_binary_60 = (_Bool)((intmax_t)nl_int_60_0 == (intmax_t)nl_int_60_1);
    if (!(nl_binary_60)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_12();
    return 0;
}
