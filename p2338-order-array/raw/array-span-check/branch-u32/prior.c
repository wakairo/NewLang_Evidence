#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
static uint32_t nl_fn_10(const uint32_t nl_local_1, const uint32_t nl_local_2);
static void nl_fn_11(void);

static uint32_t nl_fn_10(const uint32_t nl_local_1, const uint32_t nl_local_2)
{
    (void)nl_local_1;
    (void)nl_local_2;
    const uint32_t nl_int_4_0 = nl_local_1;
    const uint32_t nl_int_4_1 = nl_local_2;
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 < (uintmax_t)nl_int_4_1);
    uint32_t nl_if_value_1_5;
    if (nl_binary_4) {
        const uint32_t nl_int_4_0 = nl_local_1;
        const uint32_t nl_int_4_1 = ((uint32_t)UINTMAX_C(1));
        const uint32_t nl_binary_4 = (uint32_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
        nl_if_value_1_5 = nl_binary_4;
    } else {
        nl_if_value_1_5 = nl_local_1;
    }
    return nl_if_value_1_5;
}

static void nl_fn_11(void)
{
    const uint32_t nl_actual_2_0 = ((uint32_t)UINTMAX_C(4294967294));
    const uint32_t nl_actual_2_1 = ((uint32_t)UINTMAX_C(4294967295));
    const uint32_t nl_call_2 = nl_fn_10(nl_actual_2_0, nl_actual_2_1);
    const uint32_t nl_local_3 = nl_call_2;
    (void)nl_local_3;
    const uint32_t nl_actual_7_0 = ((uint32_t)UINTMAX_C(4294967295));
    const uint32_t nl_actual_7_1 = ((uint32_t)UINTMAX_C(4294967295));
    const uint32_t nl_call_7 = nl_fn_10(nl_actual_7_0, nl_actual_7_1);
    const uint32_t nl_local_6 = nl_call_7;
    (void)nl_local_6;
    const uint32_t nl_int_14_0 = nl_local_3;
    const uint32_t nl_int_14_1 = ((uint32_t)UINTMAX_C(4294967295));
    const _Bool nl_binary_14 = (_Bool)((uintmax_t)nl_int_14_0 == (uintmax_t)nl_int_14_1);
    if (!(nl_binary_14)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint32_t nl_int_19_0 = nl_local_6;
    const uint32_t nl_int_19_1 = ((uint32_t)UINTMAX_C(4294967295));
    const _Bool nl_binary_19 = (_Bool)((uintmax_t)nl_int_19_0 == (uintmax_t)nl_int_19_1);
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
