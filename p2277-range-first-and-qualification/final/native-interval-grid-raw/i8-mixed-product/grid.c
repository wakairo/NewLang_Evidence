#define main qualified_main
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
static int8_t nl_fn_10(const int8_t nl_local_1, const int8_t nl_local_2);
static void nl_fn_11(void);

static int8_t nl_fn_10(const int8_t nl_local_1, const int8_t nl_local_2)
{
    (void)nl_local_1;
    (void)nl_local_2;
    const int8_t nl_int_4_0 = nl_local_1;
    const int8_t nl_int_4_1 = ((int8_t)(-INTMAX_C(9) - INTMAX_C(1)));
    const _Bool nl_binary_4 = (_Bool)((intmax_t)nl_int_4_0 >= (intmax_t)nl_int_4_1);
    _Bool nl_if_value_1_5;
    if (nl_binary_4) {
        const int8_t nl_int_4_0 = nl_local_1;
        const int8_t nl_int_4_1 = ((int8_t)UINTMAX_C(2));
        const _Bool nl_binary_4 = (_Bool)((intmax_t)nl_int_4_0 <= (intmax_t)nl_int_4_1);
        nl_if_value_1_5 = nl_binary_4;
    } else {
        nl_if_value_1_5 = 0;
    }
    if (!(nl_if_value_1_5)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const int8_t nl_int_10_0 = nl_local_2;
    const int8_t nl_int_10_1 = ((int8_t)(-INTMAX_C(1) - INTMAX_C(1)));
    const _Bool nl_binary_10 = (_Bool)((intmax_t)nl_int_10_0 >= (intmax_t)nl_int_10_1);
    _Bool nl_if_value_1_11;
    if (nl_binary_10) {
        const int8_t nl_int_4_0 = nl_local_2;
        const int8_t nl_int_4_1 = ((int8_t)UINTMAX_C(12));
        const _Bool nl_binary_4 = (_Bool)((intmax_t)nl_int_4_0 <= (intmax_t)nl_int_4_1);
        nl_if_value_1_11 = nl_binary_4;
    } else {
        nl_if_value_1_11 = 0;
    }
    if (!(nl_if_value_1_11)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const int8_t nl_int_16_0 = nl_local_1;
    const int8_t nl_int_16_1 = nl_local_2;
    const int8_t nl_binary_16 = (int8_t)((intmax_t)nl_int_16_0 * (intmax_t)nl_int_16_1);
    return nl_binary_16;
}

static void nl_fn_11(void)
{
    const int8_t nl_actual_2_0 = ((int8_t)(-INTMAX_C(9) - INTMAX_C(1)));
    const int8_t nl_actual_2_1 = ((int8_t)UINTMAX_C(12));
    const int8_t nl_call_2 = nl_fn_10(nl_actual_2_0, nl_actual_2_1);
    const int8_t nl_local_3 = nl_call_2;
    (void)nl_local_3;
    (void)nl_local_3;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}

#undef main
int main(void)
{
    for (int x = -10; x <= 2; ++x) {
        for (int y = -2; y <= 12; ++y) {
            if ((intmax_t)nl_fn_10((int8_t)x, (int8_t)y) != (intmax_t)x * (intmax_t)y) return 1;
        }
    }
    return 0;
}
