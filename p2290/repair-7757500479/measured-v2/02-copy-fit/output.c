#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
_Static_assert(UINT16_MAX == 65535 && sizeof(uint16_t) == 2 && _Alignof(uint16_t) == 2, "NewLang requires the checked u16 target layout");
static uint16_t nl_fn_11(const int32_t nl_local_1);
static void nl_fn_10(void);

static uint16_t nl_fn_11(const int32_t nl_local_1)
{
    (void)nl_local_1;
    const int32_t nl_int_4_0 = nl_local_1;
    const int32_t nl_int_4_1 = ((int32_t)UINTMAX_C(3));
    const _Bool nl_binary_4 = (_Bool)((intmax_t)nl_int_4_0 < (intmax_t)nl_int_4_1);
    if (nl_binary_4) {
        return ((uint16_t)UINT16_C(17));
    } else {
    }
    const int32_t nl_int_11_0 = nl_local_1;
    const int32_t nl_int_11_1 = ((int32_t)UINTMAX_C(65538));
    const _Bool nl_binary_11 = (_Bool)((intmax_t)nl_int_11_0 > (intmax_t)nl_int_11_1);
    if (nl_binary_11) {
        return ((uint16_t)UINT16_C(17));
    } else {
    }
    const int32_t nl_int_18_0 = nl_local_1;
    const int32_t nl_int_18_1 = ((int32_t)UINTMAX_C(3));
    const int32_t nl_binary_18 = (int32_t)((intmax_t)nl_int_18_0 - (intmax_t)nl_int_18_1);
    const int32_t nl_local_2 = nl_binary_18;
    (void)nl_local_2;
    const int32_t nl_local_3 = nl_local_2;
    (void)nl_local_3;
    return (uint16_t)nl_local_3;
}

static void nl_fn_10(void)
{
    const int32_t nl_actual_2_0 = ((int32_t)UINTMAX_C(3));
    const uint16_t nl_call_2 = nl_fn_11(nl_actual_2_0);
    const uint16_t nl_local_4 = nl_call_2;
    (void)nl_local_4;
    const uint16_t nl_int_8_0 = nl_local_4;
    const uint16_t nl_int_8_1 = ((uint16_t)UINT16_C(0));
    const _Bool nl_binary_8 = (_Bool)((uintmax_t)nl_int_8_0 == (uintmax_t)nl_int_8_1);
    if (!(nl_binary_8)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const int32_t nl_actual_11_0 = ((int32_t)UINTMAX_C(65538));
    const uint16_t nl_call_11 = nl_fn_11(nl_actual_11_0);
    const uint16_t nl_local_8 = nl_call_11;
    (void)nl_local_8;
    const uint16_t nl_int_17_0 = nl_local_8;
    const uint16_t nl_int_17_1 = ((uint16_t)UINT16_C(65535));
    const _Bool nl_binary_17 = (_Bool)((uintmax_t)nl_int_17_0 == (uintmax_t)nl_int_17_1);
    if (!(nl_binary_17)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const int32_t nl_actual_20_0 = ((int32_t)UINTMAX_C(2));
    const uint16_t nl_call_20 = nl_fn_11(nl_actual_20_0);
    const uint16_t nl_local_12 = nl_call_20;
    (void)nl_local_12;
    const uint16_t nl_int_26_0 = nl_local_12;
    const uint16_t nl_int_26_1 = ((uint16_t)UINT16_C(17));
    const _Bool nl_binary_26 = (_Bool)((uintmax_t)nl_int_26_0 == (uintmax_t)nl_int_26_1);
    if (!(nl_binary_26)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const int32_t nl_actual_29_0 = ((int32_t)UINTMAX_C(65539));
    const uint16_t nl_call_29 = nl_fn_11(nl_actual_29_0);
    const uint16_t nl_local_16 = nl_call_29;
    (void)nl_local_16;
    const uint16_t nl_int_35_0 = nl_local_16;
    const uint16_t nl_int_35_1 = ((uint16_t)UINT16_C(17));
    const _Bool nl_binary_35 = (_Bool)((uintmax_t)nl_int_35_0 == (uintmax_t)nl_int_35_1);
    if (!(nl_binary_35)) {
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
