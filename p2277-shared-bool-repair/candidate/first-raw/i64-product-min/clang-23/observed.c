#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
static int64_t nl_fn_10(const int64_t nl_local_1, const int64_t nl_local_2);
static void nl_fn_11(void);

static int64_t nl_fn_10(const int64_t nl_local_1, const int64_t nl_local_2)
{
    (void)nl_local_1;
    (void)nl_local_2;
    const int64_t nl_int_4_0 = nl_local_1;
    const int64_t nl_int_4_1 = ((int64_t)(-INTMAX_C(4611686018427387903) - INTMAX_C(1)));
    const _Bool nl_binary_4 = (_Bool)((intmax_t)nl_int_4_0 >= (intmax_t)nl_int_4_1);
    _Bool nl_if_value_1_5;
    if (nl_binary_4) {
        const int64_t nl_int_4_0 = nl_local_1;
        const int64_t nl_int_4_1 = ((int64_t)(-INTMAX_C(0) - INTMAX_C(1)));
        const _Bool nl_binary_4 = (_Bool)((intmax_t)nl_int_4_0 <= (intmax_t)nl_int_4_1);
        nl_if_value_1_5 = nl_binary_4;
    } else {
        nl_if_value_1_5 = 0;
    }
    if (!(nl_if_value_1_5)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const int64_t nl_int_10_0 = nl_local_2;
    const int64_t nl_int_10_1 = ((int64_t)UINTMAX_C(1));
    const _Bool nl_binary_10 = (_Bool)((intmax_t)nl_int_10_0 >= (intmax_t)nl_int_10_1);
    _Bool nl_if_value_1_11;
    if (nl_binary_10) {
        const int64_t nl_int_4_0 = nl_local_2;
        const int64_t nl_int_4_1 = ((int64_t)UINTMAX_C(2));
        const _Bool nl_binary_4 = (_Bool)((intmax_t)nl_int_4_0 <= (intmax_t)nl_int_4_1);
        nl_if_value_1_11 = nl_binary_4;
    } else {
        nl_if_value_1_11 = 0;
    }
    if (!(nl_if_value_1_11)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const int64_t nl_int_16_0 = nl_local_1;
    const int64_t nl_int_16_1 = nl_local_2;
    const int64_t nl_binary_16 = (int64_t)((intmax_t)nl_int_16_0 * (intmax_t)nl_int_16_1);
    return nl_binary_16;
}

static void nl_fn_11(void)
{
    const int64_t nl_actual_2_0 = ((int64_t)(-INTMAX_C(4611686018427387903) - INTMAX_C(1)));
    const int64_t nl_actual_2_1 = ((int64_t)UINTMAX_C(2));
    const int64_t nl_call_2 = nl_fn_10(nl_actual_2_0, nl_actual_2_1);
    const int64_t nl_int_6_0 = nl_call_2;
    const int64_t nl_int_6_1 = ((int64_t)(-INTMAX_C(9223372036854775807) - INTMAX_C(1)));
    const _Bool nl_binary_6 = (_Bool)((intmax_t)nl_int_6_0 == (intmax_t)nl_int_6_1);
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
