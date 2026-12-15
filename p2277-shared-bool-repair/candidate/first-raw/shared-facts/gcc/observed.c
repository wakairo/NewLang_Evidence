#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
static uint8_t nl_fn_10(const uint8_t nl_local_1, const uint8_t nl_local_2);
static void nl_fn_11(void);

static uint8_t nl_fn_10(const uint8_t nl_local_1, const uint8_t nl_local_2)
{
    (void)nl_local_1;
    (void)nl_local_2;
    const uint8_t nl_int_4_0 = nl_local_1;
    const uint8_t nl_int_4_1 = 10;
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 >= (uintmax_t)nl_int_4_1);
    _Bool nl_if_value_1_5;
    if (nl_binary_4) {
        const uint8_t nl_int_4_0 = nl_local_1;
        const uint8_t nl_int_4_1 = 15;
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 <= (uintmax_t)nl_int_4_1);
        nl_if_value_1_5 = nl_binary_4;
    } else {
        nl_if_value_1_5 = 0;
    }
    if (!(nl_if_value_1_5)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_10_0 = nl_local_2;
    const uint8_t nl_int_10_1 = 1;
    const _Bool nl_binary_10 = (_Bool)((uintmax_t)nl_int_10_0 >= (uintmax_t)nl_int_10_1);
    _Bool nl_if_value_1_11;
    if (nl_binary_10) {
        const uint8_t nl_int_4_0 = nl_local_2;
        const uint8_t nl_int_4_1 = 10;
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 <= (uintmax_t)nl_int_4_1);
        nl_if_value_1_11 = nl_binary_4;
    } else {
        nl_if_value_1_11 = 0;
    }
    if (!(nl_if_value_1_11)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_local_3 = nl_local_1;
    (void)nl_local_3;
    const uint8_t nl_local_4 = nl_local_2;
    (void)nl_local_4;
    const uint8_t nl_int_22_0 = nl_local_3;
    const uint8_t nl_int_22_1 = nl_local_4;
    const uint8_t nl_binary_22 = (uint8_t)((uintmax_t)nl_int_22_0 - (uintmax_t)nl_int_22_1);
    const uint8_t nl_local_5 = nl_binary_22;
    (void)nl_local_5;
    const uint8_t nl_int_27_0 = nl_local_3;
    const uint8_t nl_int_27_1 = nl_local_4;
    const uint8_t nl_binary_27 = (uint8_t)((uintmax_t)nl_int_27_0 * (uintmax_t)nl_int_27_1);
    const uint8_t nl_local_6 = nl_binary_27;
    (void)nl_local_6;
    const uint8_t nl_int_32_0 = nl_local_3;
    const uint8_t nl_int_32_1 = nl_local_4;
    const uint8_t nl_binary_32 = (uint8_t)((uintmax_t)nl_int_32_0 + (uintmax_t)nl_int_32_1);
    const uint8_t nl_local_7 = nl_binary_32;
    (void)nl_local_7;
    const uint8_t nl_int_37_0 = nl_local_5;
    const uint8_t nl_int_37_1 = 5;
    const _Bool nl_binary_37 = (_Bool)((uintmax_t)nl_int_37_0 == (uintmax_t)nl_int_37_1);
    _Bool nl_if_value_1_38;
    if (nl_binary_37) {
        const uint8_t nl_int_4_0 = nl_local_6;
        const uint8_t nl_int_4_1 = 126;
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
        nl_if_value_1_38 = nl_binary_4;
    } else {
        nl_if_value_1_38 = 0;
    }
    uint8_t nl_if_value_1_39;
    if (nl_if_value_1_38) {
        nl_if_value_1_39 = nl_local_7;
    } else {
        nl_if_value_1_39 = 0;
    }
    return nl_if_value_1_39;
}

static void nl_fn_11(void)
{
    const uint8_t nl_actual_2_0 = 14;
    const uint8_t nl_actual_2_1 = 9;
    const uint8_t nl_call_2 = nl_fn_10(nl_actual_2_0, nl_actual_2_1);
    const uint8_t nl_local_8 = nl_call_2;
    if (nl_local_8 != 23) abort();
    (void)nl_local_8;
    (void)nl_local_8;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
