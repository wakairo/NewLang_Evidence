#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
static int32_t nl_fn_10(const int32_t nl_local_1, const int32_t nl_local_2);
static void nl_fn_11(void);

static int32_t nl_fn_10(const int32_t nl_local_1, const int32_t nl_local_2)
{
    (void)nl_local_1;
    (void)nl_local_2;
    const int32_t nl_local_3 = nl_local_1;
    (void)nl_local_3;
    const int32_t nl_local_4 = nl_local_2;
    (void)nl_local_4;
    const int32_t nl_int_10_0 = nl_local_4;
    const int32_t nl_int_10_1 = nl_local_3;
    const _Bool nl_binary_10 = (_Bool)((intmax_t)nl_int_10_0 > (intmax_t)nl_int_10_1);
    int32_t nl_if_value_1_11;
    if (nl_binary_10) {
        const int32_t nl_int_4_0 = nl_local_1;
        const int32_t nl_int_4_1 = ((int32_t)UINTMAX_C(1));
        const int32_t nl_binary_4 = (int32_t)((intmax_t)nl_int_4_0 + (intmax_t)nl_int_4_1);
        nl_if_value_1_11 = nl_binary_4;
    } else {
        nl_if_value_1_11 = nl_local_1;
    }
    return nl_if_value_1_11;
}

static void nl_fn_11(void)
{
    const int32_t nl_actual_2_0 = ((int32_t)(-INTMAX_C(2) - INTMAX_C(1)));
    const int32_t nl_actual_2_1 = ((int32_t)(-INTMAX_C(0) - INTMAX_C(1)));
    const int32_t nl_call_2 = nl_fn_10(nl_actual_2_0, nl_actual_2_1);
    const int32_t nl_local_5 = nl_call_2;
    (void)nl_local_5;
    const int32_t nl_actual_7_0 = ((int32_t)UINTMAX_C(2147483647));
    const int32_t nl_actual_7_1 = ((int32_t)UINTMAX_C(2147483647));
    const int32_t nl_call_7 = nl_fn_10(nl_actual_7_0, nl_actual_7_1);
    const int32_t nl_local_10 = nl_call_7;
    (void)nl_local_10;
    const int32_t nl_int_14_0 = nl_local_5;
    const int32_t nl_int_14_1 = ((int32_t)(-INTMAX_C(1) - INTMAX_C(1)));
    const _Bool nl_binary_14 = (_Bool)((intmax_t)nl_int_14_0 == (intmax_t)nl_int_14_1);
    if (!(nl_binary_14)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const int32_t nl_int_19_0 = nl_local_10;
    const int32_t nl_int_19_1 = ((int32_t)UINTMAX_C(2147483647));
    const _Bool nl_binary_19 = (_Bool)((intmax_t)nl_int_19_0 == (intmax_t)nl_int_19_1);
    if (!(nl_binary_19)) {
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
