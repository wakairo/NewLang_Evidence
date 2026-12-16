#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
_Static_assert(UINT16_MAX == 65535 && sizeof(uint16_t) == 2 && _Alignof(uint16_t) == 2, "NewLang requires the checked u16 target layout");
static uint16_t nl_fn_11(const int32_t nl_local_1, const _Bool nl_local_2);
static void nl_fn_10(void);

static uint16_t nl_fn_11(const int32_t nl_local_1, const _Bool nl_local_2)
{
    (void)nl_local_1;
    (void)nl_local_2;
    const int32_t nl_int_4_0 = nl_local_1;
    const int32_t nl_int_4_1 = ((int32_t)UINTMAX_C(3));
    const _Bool nl_binary_4 = (_Bool)((intmax_t)nl_int_4_0 < (intmax_t)nl_int_4_1);
    if (nl_binary_4) {
        return ((uint16_t)UINT16_C(17));
    } else {
    }
    const int32_t nl_int_11_0 = nl_local_1;
    const int32_t nl_int_11_1 = ((int32_t)UINTMAX_C(65539));
    const _Bool nl_binary_11 = (_Bool)((intmax_t)nl_int_11_0 > (intmax_t)nl_int_11_1);
    if (nl_binary_11) {
        return ((uint16_t)UINT16_C(17));
    } else {
    }
    const int32_t nl_int_18_0 = nl_local_1;
    const int32_t nl_int_18_1 = ((int32_t)UINTMAX_C(3));
    const int32_t nl_binary_18 = (int32_t)((intmax_t)nl_int_18_0 - (intmax_t)nl_int_18_1);
    const int32_t nl_local_3 = nl_binary_18;
    (void)nl_local_3;
    if (nl_local_2) {
        const int32_t nl_int_4_0 = nl_local_3;
        const int32_t nl_int_4_1 = ((int32_t)UINTMAX_C(65535));
        const _Bool nl_binary_4 = (_Bool)((intmax_t)nl_int_4_0 > (intmax_t)nl_int_4_1);
        if (nl_binary_4) {
            return ((uint16_t)UINT16_C(23));
        } else {
        }
    } else {
        const int32_t nl_int_4_0 = nl_local_3;
        const int32_t nl_int_4_1 = ((int32_t)UINTMAX_C(65000));
        const _Bool nl_binary_4 = (_Bool)((intmax_t)nl_int_4_0 > (intmax_t)nl_int_4_1);
        if (nl_binary_4) {
            return ((uint16_t)UINT16_C(29));
        } else {
        }
    }
    const int32_t nl_local_4 = nl_local_3;
    (void)nl_local_4;
    return (uint16_t)nl_local_4;
}

static void nl_fn_10(void)
{
    const int32_t nl_actual_2_0 = ((int32_t)UINTMAX_C(65538));
    const int32_t nl_int_6_0 = ((int32_t)UINTMAX_C(1));
    const int32_t nl_int_6_1 = ((int32_t)UINTMAX_C(1));
    const _Bool nl_binary_6 = (_Bool)((intmax_t)nl_int_6_0 == (intmax_t)nl_int_6_1);
    const _Bool nl_actual_2_1 = nl_binary_6;
    const uint16_t nl_call_2 = nl_fn_11(nl_actual_2_0, nl_actual_2_1);
    const uint16_t nl_local_5 = nl_call_2;
    (void)nl_local_5;
    const uint16_t nl_int_11_0 = nl_local_5;
    const uint16_t nl_int_11_1 = ((uint16_t)UINT16_C(65535));
    const _Bool nl_binary_11 = (_Bool)((uintmax_t)nl_int_11_0 == (uintmax_t)nl_int_11_1);
    if (!(nl_binary_11)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const int32_t nl_actual_14_0 = ((int32_t)UINTMAX_C(65003));
    const int32_t nl_int_18_0 = ((int32_t)UINTMAX_C(1));
    const int32_t nl_int_18_1 = ((int32_t)UINTMAX_C(0));
    const _Bool nl_binary_18 = (_Bool)((intmax_t)nl_int_18_0 == (intmax_t)nl_int_18_1);
    const _Bool nl_actual_14_1 = nl_binary_18;
    const uint16_t nl_call_14 = nl_fn_11(nl_actual_14_0, nl_actual_14_1);
    const uint16_t nl_local_10 = nl_call_14;
    (void)nl_local_10;
    const uint16_t nl_int_23_0 = nl_local_10;
    const uint16_t nl_int_23_1 = ((uint16_t)UINT16_C(65000));
    const _Bool nl_binary_23 = (_Bool)((uintmax_t)nl_int_23_0 == (uintmax_t)nl_int_23_1);
    if (!(nl_binary_23)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const int32_t nl_actual_26_0 = ((int32_t)UINTMAX_C(65539));
    const int32_t nl_int_30_0 = ((int32_t)UINTMAX_C(1));
    const int32_t nl_int_30_1 = ((int32_t)UINTMAX_C(1));
    const _Bool nl_binary_30 = (_Bool)((intmax_t)nl_int_30_0 == (intmax_t)nl_int_30_1);
    const _Bool nl_actual_26_1 = nl_binary_30;
    const uint16_t nl_call_26 = nl_fn_11(nl_actual_26_0, nl_actual_26_1);
    const uint16_t nl_local_15 = nl_call_26;
    (void)nl_local_15;
    const uint16_t nl_int_35_0 = nl_local_15;
    const uint16_t nl_int_35_1 = ((uint16_t)UINT16_C(23));
    const _Bool nl_binary_35 = (_Bool)((uintmax_t)nl_int_35_0 == (uintmax_t)nl_int_35_1);
    if (!(nl_binary_35)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const int32_t nl_actual_38_0 = ((int32_t)UINTMAX_C(65539));
    const int32_t nl_int_42_0 = ((int32_t)UINTMAX_C(1));
    const int32_t nl_int_42_1 = ((int32_t)UINTMAX_C(0));
    const _Bool nl_binary_42 = (_Bool)((intmax_t)nl_int_42_0 == (intmax_t)nl_int_42_1);
    const _Bool nl_actual_38_1 = nl_binary_42;
    const uint16_t nl_call_38 = nl_fn_11(nl_actual_38_0, nl_actual_38_1);
    const uint16_t nl_local_20 = nl_call_38;
    (void)nl_local_20;
    const uint16_t nl_int_47_0 = nl_local_20;
    const uint16_t nl_int_47_1 = ((uint16_t)UINT16_C(29));
    const _Bool nl_binary_47 = (_Bool)((uintmax_t)nl_int_47_0 == (uintmax_t)nl_int_47_1);
    if (!(nl_binary_47)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
