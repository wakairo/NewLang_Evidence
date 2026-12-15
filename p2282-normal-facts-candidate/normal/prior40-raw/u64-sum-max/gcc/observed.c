#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
static uint64_t nl_fn_10(const uint64_t nl_local_1, const uint64_t nl_local_2);
static void nl_fn_11(void);

static uint64_t nl_fn_10(const uint64_t nl_local_1, const uint64_t nl_local_2)
{
    (void)nl_local_1;
    (void)nl_local_2;
    const uint64_t nl_int_4_0 = nl_local_1;
    const uint64_t nl_int_4_1 = ((uint64_t)UINTMAX_C(1));
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 >= (uintmax_t)nl_int_4_1);
    _Bool nl_if_value_1_5;
    if (nl_binary_4) {
        const uint64_t nl_int_4_0 = nl_local_1;
        const uint64_t nl_int_4_1 = ((uint64_t)UINTMAX_C(18446744073709551614));
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 <= (uintmax_t)nl_int_4_1);
        nl_if_value_1_5 = nl_binary_4;
    } else {
        nl_if_value_1_5 = 0;
    }
    if (!(nl_if_value_1_5)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint64_t nl_int_10_0 = nl_local_2;
    const uint64_t nl_int_10_1 = ((uint64_t)UINTMAX_C(0));
    const _Bool nl_binary_10 = (_Bool)((uintmax_t)nl_int_10_0 >= (uintmax_t)nl_int_10_1);
    _Bool nl_if_value_1_11;
    if (nl_binary_10) {
        const uint64_t nl_int_4_0 = nl_local_2;
        const uint64_t nl_int_4_1 = ((uint64_t)UINTMAX_C(1));
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 <= (uintmax_t)nl_int_4_1);
        nl_if_value_1_11 = nl_binary_4;
    } else {
        nl_if_value_1_11 = 0;
    }
    if (!(nl_if_value_1_11)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint64_t nl_int_16_0 = nl_local_1;
    const uint64_t nl_int_16_1 = nl_local_2;
    const uint64_t nl_binary_16 = (uint64_t)((uintmax_t)nl_int_16_0 + (uintmax_t)nl_int_16_1);
    return nl_binary_16;
}

static void nl_fn_11(void)
{
    const uint64_t nl_actual_2_0 = ((uint64_t)UINTMAX_C(18446744073709551614));
    const uint64_t nl_actual_2_1 = ((uint64_t)UINTMAX_C(1));
    const uint64_t nl_call_2 = nl_fn_10(nl_actual_2_0, nl_actual_2_1);
    const uint64_t nl_int_6_0 = nl_call_2;
    const uint64_t nl_int_6_1 = ((uint64_t)UINTMAX_C(18446744073709551615));
    const _Bool nl_binary_6 = (_Bool)((uintmax_t)nl_int_6_0 == (uintmax_t)nl_int_6_1);
    uint8_t nl_if_value_1_7;
    if (nl_binary_6) {
        nl_if_value_1_7 = 1;
    } else {
        nl_if_value_1_7 = 0;
    }
    const uint8_t nl_local_3 = nl_if_value_1_7;
    if (nl_local_3 != 1) abort();
    (void)nl_local_3;
    (void)nl_local_3;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
