#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
static uint8_t nl_fn_10(const uint8_t nl_local_1, const uint8_t nl_local_2);
static void nl_fn_11(void);

static uint8_t nl_fn_10(const uint8_t nl_local_1, const uint8_t nl_local_2)
{
    (void)nl_local_1;
    (void)nl_local_2;
    const uint8_t nl_int_4_0 = nl_local_1;
    const uint8_t nl_int_4_1 = 250;
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 <= (uintmax_t)nl_int_4_1);
    const _Bool nl_local_3 = nl_binary_4;
    (void)nl_local_3;
    const _Bool nl_local_4 = nl_local_3;
    (void)nl_local_4;
    _Bool nl_if_value_1_11;
    if (nl_local_3) {
        nl_if_value_1_11 = nl_local_4;
    } else {
        nl_if_value_1_11 = 0;
    }
    const _Bool nl_local_5 = nl_if_value_1_11;
    (void)nl_local_5;
    _Bool nl_if_value_1_15;
    if (nl_local_5) {
        nl_if_value_1_15 = nl_local_4;
    } else {
        nl_if_value_1_15 = 0;
    }
    const _Bool nl_local_6 = nl_if_value_1_15;
    (void)nl_local_6;
    _Bool nl_if_value_1_19;
    if (nl_local_6) {
        nl_if_value_1_19 = nl_local_5;
    } else {
        nl_if_value_1_19 = 0;
    }
    const _Bool nl_local_7 = nl_if_value_1_19;
    (void)nl_local_7;
    _Bool nl_if_value_1_23;
    if (nl_local_7) {
        nl_if_value_1_23 = nl_local_6;
    } else {
        nl_if_value_1_23 = 0;
    }
    const _Bool nl_local_8 = nl_if_value_1_23;
    (void)nl_local_8;
    const uint8_t nl_int_28_0 = nl_local_2;
    const uint8_t nl_int_28_1 = 5;
    const _Bool nl_binary_28 = (_Bool)((uintmax_t)nl_int_28_0 <= (uintmax_t)nl_int_28_1);
    const _Bool nl_local_9 = nl_binary_28;
    (void)nl_local_9;
    _Bool nl_if_value_1_32;
    if (nl_local_8) {
        nl_if_value_1_32 = nl_local_9;
    } else {
        nl_if_value_1_32 = 0;
    }
    uint8_t nl_if_value_1_33;
    if (nl_if_value_1_32) {
        const uint8_t nl_int_4_0 = nl_local_1;
        const uint8_t nl_int_4_1 = nl_local_2;
        const uint8_t nl_binary_4 = (uint8_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
        nl_if_value_1_33 = nl_binary_4;
    } else {
        nl_if_value_1_33 = 0;
    }
    return nl_if_value_1_33;
}

static void nl_fn_11(void)
{
    const uint8_t nl_actual_2_0 = 247;
    const uint8_t nl_actual_2_1 = 5;
    const uint8_t nl_call_2 = nl_fn_10(nl_actual_2_0, nl_actual_2_1);
    const uint8_t nl_local_10 = nl_call_2;
    if (nl_local_10 != 252) abort();
    (void)nl_local_10;
    (void)nl_local_10;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
