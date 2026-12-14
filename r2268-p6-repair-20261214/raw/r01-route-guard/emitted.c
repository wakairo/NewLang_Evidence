#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
static uint8_t nl_fn_12(const _Bool nl_local_3, const uint8_t nl_local_4);
static uint8_t nl_fn_11(void);
static void nl_fn_10(void);

static uint8_t nl_fn_12(const _Bool nl_local_3, const uint8_t nl_local_4)
{
    (void)nl_local_3;
    (void)nl_local_4;
    const uint8_t nl_local_5 = nl_local_4;
    (void)nl_local_5;
    uint8_t nl_if_value_1_6;
    if (nl_local_3) {
        const uint8_t nl_int_4_0 = nl_local_5;
        const uint8_t nl_int_4_1 = 37;
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
        uint8_t nl_if_value_2_5;
        if (nl_binary_4) {
            nl_if_value_2_5 = nl_local_4;
        } else {
            nl_if_value_2_5 = 61;
        }
        nl_if_value_1_6 = nl_if_value_2_5;
    } else {
        nl_if_value_1_6 = nl_local_5;
    }
    return nl_if_value_1_6;
}

static uint8_t nl_fn_11(void)
{
    const uint8_t nl_int_4_0 = 8;
    const uint8_t nl_int_4_1 = 8;
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
    const _Bool nl_local_1 = nl_binary_4;
    (void)nl_local_1;
    const uint8_t nl_int_9_0 = 8;
    const uint8_t nl_int_9_1 = 9;
    const _Bool nl_binary_9 = (_Bool)((uintmax_t)nl_int_9_0 == (uintmax_t)nl_int_9_1);
    const _Bool nl_local_2 = nl_binary_9;
    (void)nl_local_2;
    const _Bool nl_actual_12_0 = nl_local_1;
    const uint8_t nl_actual_12_1 = 37;
    const uint8_t nl_call_12 = nl_fn_12(nl_actual_12_0, nl_actual_12_1);
    const uint8_t nl_local_6 = nl_call_12;
    (void)nl_local_6;
    const _Bool nl_actual_17_0 = nl_local_1;
    const uint8_t nl_actual_17_1 = 19;
    const uint8_t nl_call_17 = nl_fn_12(nl_actual_17_0, nl_actual_17_1);
    const uint8_t nl_local_10 = nl_call_17;
    (void)nl_local_10;
    const _Bool nl_actual_22_0 = nl_local_2;
    const uint8_t nl_actual_22_1 = 19;
    const uint8_t nl_call_22 = nl_fn_12(nl_actual_22_0, nl_actual_22_1);
    const uint8_t nl_local_14 = nl_call_22;
    (void)nl_local_14;
    const uint8_t nl_int_29_0 = nl_local_6;
    const uint8_t nl_int_29_1 = 37;
    const _Bool nl_binary_29 = (_Bool)((uintmax_t)nl_int_29_0 == (uintmax_t)nl_int_29_1);
    uint8_t nl_if_value_1_30;
    if (nl_binary_29) {
        const uint8_t nl_int_4_0 = nl_local_10;
        const uint8_t nl_int_4_1 = 61;
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
        uint8_t nl_if_value_2_5;
        if (nl_binary_4) {
            const uint8_t nl_int_4_0 = nl_local_14;
            const uint8_t nl_int_4_1 = 19;
            const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
            uint8_t nl_if_value_3_5;
            if (nl_binary_4) {
                nl_if_value_3_5 = 0;
            } else {
                nl_if_value_3_5 = 3;
            }
            nl_if_value_2_5 = nl_if_value_3_5;
        } else {
            nl_if_value_2_5 = 2;
        }
        nl_if_value_1_30 = nl_if_value_2_5;
    } else {
        nl_if_value_1_30 = 1;
    }
    return nl_if_value_1_30;
}

static void nl_fn_10(void)
{
    const uint8_t nl_call_2 = nl_fn_11();
    (void)nl_call_2;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
