#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
static int32_t nl_fn_10(const int32_t nl_local_1);
static void nl_fn_11(void);

static int32_t nl_fn_10(const int32_t nl_local_1)
{
    (void)nl_local_1;
    int32_t nl_loop_value_3;
    int32_t nl_loop_carry_3 = ((int32_t)UINTMAX_C(0));
    for (;;) {
        const int32_t nl_local_2 = nl_loop_carry_3;
        (void)nl_local_2;
        const int32_t nl_int_4_0 = nl_local_2;
        const int32_t nl_int_4_1 = nl_local_1;
        const _Bool nl_binary_4 = (_Bool)((intmax_t)nl_int_4_0 < (intmax_t)nl_int_4_1);
        if (nl_binary_4) {
            const int32_t nl_int_4_0 = nl_local_2;
            const int32_t nl_int_4_1 = ((int32_t)UINTMAX_C(1));
            const uintmax_t nl_bits_4 = ((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1) & UINTMAX_C(4294967295);
            const int32_t nl_binary_4 = (int32_t)(nl_bits_4 <= UINTMAX_C(2147483647) ? (intmax_t)nl_bits_4 : -INTMAX_C(1) - (intmax_t)(UINTMAX_C(4294967295) ^ nl_bits_4));
            const int32_t nl_loop_next_5_0 = nl_binary_4;
            nl_loop_carry_3 = nl_loop_next_5_0;
            continue;
        } else {
            nl_loop_value_3 = nl_local_2;
            break;
        }
    }
    return nl_loop_value_3;
}

static void nl_fn_11(void)
{
    const int32_t nl_actual_2_0 = ((int32_t)UINTMAX_C(0));
    const int32_t nl_call_2 = nl_fn_10(nl_actual_2_0);
    const int32_t nl_local_2 = nl_call_2;
    (void)nl_local_2;
    const int32_t nl_actual_6_0 = ((int32_t)UINTMAX_C(5));
    const int32_t nl_call_6 = nl_fn_10(nl_actual_6_0);
    const int32_t nl_local_4 = nl_call_6;
    (void)nl_local_4;
    const int32_t nl_int_12_0 = nl_local_2;
    const int32_t nl_int_12_1 = ((int32_t)UINTMAX_C(0));
    const _Bool nl_binary_12 = (_Bool)((intmax_t)nl_int_12_0 == (intmax_t)nl_int_12_1);
    if (!(nl_binary_12)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const int32_t nl_int_17_0 = nl_local_4;
    const int32_t nl_int_17_1 = ((int32_t)UINTMAX_C(5));
    const _Bool nl_binary_17 = (_Bool)((intmax_t)nl_int_17_0 == (intmax_t)nl_int_17_1);
    if (!(nl_binary_17)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
