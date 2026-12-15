#define main qualified_main
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
_Static_assert(UINT16_MAX == 65535 && sizeof(uint16_t) == 2 && _Alignof(uint16_t) == 2, "NewLang requires the checked u16 target layout");
static uint16_t nl_fn_10(const uint16_t nl_local_1, const uint16_t nl_local_2);
static void nl_fn_11(void);

static uint16_t nl_fn_10(const uint16_t nl_local_1, const uint16_t nl_local_2)
{
    (void)nl_local_1;
    (void)nl_local_2;
    const uint16_t nl_int_4_0 = nl_local_1;
    const uint16_t nl_int_4_1 = ((uint16_t)UINT16_C(65000));
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 >= (uintmax_t)nl_int_4_1);
    _Bool nl_if_value_1_5;
    if (nl_binary_4) {
        const uint16_t nl_int_4_0 = nl_local_1;
        const uint16_t nl_int_4_1 = ((uint16_t)UINT16_C(65520));
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 <= (uintmax_t)nl_int_4_1);
        nl_if_value_1_5 = nl_binary_4;
    } else {
        nl_if_value_1_5 = 0;
    }
    if (!(nl_if_value_1_5)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint16_t nl_int_10_0 = nl_local_2;
    const uint16_t nl_int_10_1 = ((uint16_t)UINT16_C(1));
    const _Bool nl_binary_10 = (_Bool)((uintmax_t)nl_int_10_0 >= (uintmax_t)nl_int_10_1);
    _Bool nl_if_value_1_11;
    if (nl_binary_10) {
        const uint16_t nl_int_4_0 = nl_local_2;
        const uint16_t nl_int_4_1 = ((uint16_t)UINT16_C(15));
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 <= (uintmax_t)nl_int_4_1);
        nl_if_value_1_11 = nl_binary_4;
    } else {
        nl_if_value_1_11 = 0;
    }
    if (!(nl_if_value_1_11)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint16_t nl_int_16_0 = nl_local_1;
    const uint16_t nl_int_16_1 = nl_local_2;
    const uint16_t nl_binary_16 = (uint16_t)((uintmax_t)nl_int_16_0 + (uintmax_t)nl_int_16_1);
    return nl_binary_16;
}

static void nl_fn_11(void)
{
    const uint16_t nl_actual_2_0 = ((uint16_t)UINT16_C(65520));
    const uint16_t nl_actual_2_1 = ((uint16_t)UINT16_C(15));
    const uint16_t nl_call_2 = nl_fn_10(nl_actual_2_0, nl_actual_2_1);
    const uint16_t nl_local_3 = nl_call_2;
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
    for (int x = 65000; x <= 65520; ++x) {
        for (int y = 1; y <= 15; ++y) {
            if ((intmax_t)nl_fn_10((uint16_t)x, (uint16_t)y) != (intmax_t)x + (intmax_t)y) return 1;
        }
    }
    return 0;
}
