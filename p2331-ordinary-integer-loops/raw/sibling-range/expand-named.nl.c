#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
_Static_assert(UINT16_MAX == 65535 && sizeof(uint16_t) == 2 && _Alignof(uint16_t) == 2, "NewLang requires the checked u16 target layout");
static uint32_t nl_fn_10(const uint8_t nl_local_1);
static int32_t nl_fn_13(const int8_t nl_local_3);
static uint32_t nl_fn_11(const uint16_t nl_local_11);
static void nl_fn_12(void);

static uint32_t nl_fn_10(const uint8_t nl_local_1)
{
    (void)nl_local_1;
    const uint32_t nl_int_5_0 = (uint32_t)nl_local_1;
    const uint32_t nl_int_5_1 = ((uint32_t)UINTMAX_C(1));
    const uint32_t nl_binary_5 = (uint32_t)((uintmax_t)nl_int_5_0 + (uintmax_t)nl_int_5_1);
    return nl_binary_5;
}

static int32_t nl_fn_13(const int8_t nl_local_3)
{
    (void)nl_local_3;
    const int32_t nl_local_4 = (int32_t)nl_local_3;
    (void)nl_local_4;
    const int32_t nl_local_5 = nl_local_4;
    (void)nl_local_5;
    const int32_t nl_int_11_0 = nl_local_5;
    const int32_t nl_int_11_1 = ((int32_t)UINTMAX_C(5));
    const int32_t nl_binary_11 = (int32_t)((intmax_t)nl_int_11_0 - (intmax_t)nl_int_11_1);
    return nl_binary_11;
}

static uint32_t nl_fn_11(const uint16_t nl_local_11)
{
    (void)nl_local_11;
    const uint16_t nl_int_4_0 = nl_local_11;
    const uint16_t nl_int_4_1 = ((uint16_t)UINT16_C(90));
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 < (uintmax_t)nl_int_4_1);
    uint32_t nl_if_value_1_5;
    if (nl_binary_4) {
        const uint16_t nl_local_12 = nl_local_11;
        (void)nl_local_12;
        const uint32_t nl_local_13 = (uint32_t)nl_local_12;
        (void)nl_local_13;
        const uint32_t nl_int_11_0 = nl_local_13;
        const uint32_t nl_int_11_1 = ((uint32_t)UINTMAX_C(4294967206));
        const uint32_t nl_binary_11 = (uint32_t)((uintmax_t)nl_int_11_0 + (uintmax_t)nl_int_11_1);
        nl_if_value_1_5 = nl_binary_11;
    } else {
        nl_if_value_1_5 = ((uint32_t)UINTMAX_C(0));
    }
    return nl_if_value_1_5;
}

static void nl_fn_12(void)
{
    const uint8_t nl_actual_2_0 = 255;
    const uint32_t nl_call_2 = nl_fn_10(nl_actual_2_0);
    const uint32_t nl_local_2 = nl_call_2;
    (void)nl_local_2;
    const uint32_t nl_int_8_0 = nl_local_2;
    const uint32_t nl_int_8_1 = ((uint32_t)UINTMAX_C(256));
    const _Bool nl_binary_8 = (_Bool)((uintmax_t)nl_int_8_0 == (uintmax_t)nl_int_8_1);
    if (!(nl_binary_8)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const int8_t nl_actual_11_0 = ((int8_t)(-INTMAX_C(127) - INTMAX_C(1)));
    const int32_t nl_call_11 = nl_fn_13(nl_actual_11_0);
    const int32_t nl_local_6 = nl_call_11;
    (void)nl_local_6;
    const int32_t nl_int_17_0 = nl_local_6;
    const int32_t nl_int_17_1 = ((int32_t)(-INTMAX_C(132) - INTMAX_C(1)));
    const _Bool nl_binary_17 = (_Bool)((intmax_t)nl_int_17_0 == (intmax_t)nl_int_17_1);
    if (!(nl_binary_17)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const int8_t nl_actual_20_0 = ((int8_t)UINTMAX_C(127));
    const int32_t nl_call_20 = nl_fn_13(nl_actual_20_0);
    const int32_t nl_local_10 = nl_call_20;
    (void)nl_local_10;
    const int32_t nl_int_26_0 = nl_local_10;
    const int32_t nl_int_26_1 = ((int32_t)UINTMAX_C(122));
    const _Bool nl_binary_26 = (_Bool)((intmax_t)nl_int_26_0 == (intmax_t)nl_int_26_1);
    if (!(nl_binary_26)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint16_t nl_actual_29_0 = ((uint16_t)UINT16_C(89));
    const uint32_t nl_call_29 = nl_fn_11(nl_actual_29_0);
    const uint32_t nl_local_12 = nl_call_29;
    (void)nl_local_12;
    const uint32_t nl_int_35_0 = nl_local_12;
    const uint32_t nl_int_35_1 = ((uint32_t)UINTMAX_C(4294967295));
    const _Bool nl_binary_35 = (_Bool)((uintmax_t)nl_int_35_0 == (uintmax_t)nl_int_35_1);
    if (!(nl_binary_35)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint16_t nl_actual_38_0 = ((uint16_t)UINT16_C(90));
    const uint32_t nl_call_38 = nl_fn_11(nl_actual_38_0);
    const uint32_t nl_local_14 = nl_call_38;
    (void)nl_local_14;
    const uint32_t nl_int_44_0 = nl_local_14;
    const uint32_t nl_int_44_1 = ((uint32_t)UINTMAX_C(0));
    const _Bool nl_binary_44 = (_Bool)((uintmax_t)nl_int_44_0 == (uintmax_t)nl_int_44_1);
    if (!(nl_binary_44)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_12();
    return 0;
}
