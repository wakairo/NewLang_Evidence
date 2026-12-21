#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(UINT16_MAX == 65535 && sizeof(uint16_t) == 2 && _Alignof(uint16_t) == 2, "NewLang requires the checked u16 target layout");
static uint8_t nl_fn_10(const uint8_t nl_local_1);
static uint8_t nl_fn_13(const uint8_t nl_local_3);
static uint8_t nl_fn_12(const size_t nl_local_11);
static int8_t nl_fn_14(const int8_t nl_local_13);
static int8_t nl_fn_15(const int32_t nl_local_15);
static int8_t nl_fn_16(const int32_t nl_local_19);
static void nl_fn_11(void);

static uint8_t nl_fn_10(const uint8_t nl_local_1)
{
    (void)nl_local_1;
    const uint16_t nl_int_5_0 = (uint16_t)nl_local_1;
    const uint16_t nl_int_5_1 = ((uint16_t)UINT16_C(2));
    const uint16_t nl_binary_5 = (uint16_t)((uintmax_t)nl_int_5_0 / (uintmax_t)nl_int_5_1);
    return (uint8_t)nl_binary_5;
}

static uint8_t nl_fn_13(const uint8_t nl_local_3)
{
    (void)nl_local_3;
    const uint32_t nl_int_5_0 = (uint32_t)nl_local_3;
    const uint32_t nl_int_5_1 = ((uint32_t)UINTMAX_C(7));
    const uint32_t nl_binary_5 = (uint32_t)((uintmax_t)nl_int_5_0 % (uintmax_t)nl_int_5_1);
    const uint32_t nl_local_4 = nl_binary_5;
    (void)nl_local_4;
    const uint32_t nl_local_5 = nl_local_4;
    (void)nl_local_5;
    return (uint8_t)nl_local_5;
}

static uint8_t nl_fn_12(const size_t nl_local_11)
{
    (void)nl_local_11;
    const size_t nl_binary_4 = nl_local_11 % ((size_t)UINTMAX_C(7));
    return (uint8_t)nl_binary_4;
}

static int8_t nl_fn_14(const int8_t nl_local_13)
{
    (void)nl_local_13;
    const int16_t nl_int_5_0 = (int16_t)nl_local_13;
    const int16_t nl_int_5_1 = ((int16_t)(-INTMAX_C(1) - INTMAX_C(1)));
    const int16_t nl_binary_5 = (int16_t)((intmax_t)nl_int_5_0 / (intmax_t)nl_int_5_1);
    return (int8_t)nl_binary_5;
}

static int8_t nl_fn_15(const int32_t nl_local_15)
{
    (void)nl_local_15;
    const int32_t nl_int_4_0 = nl_local_15;
    const int32_t nl_int_4_1 = ((int32_t)(-INTMAX_C(6) - INTMAX_C(1)));
    const int32_t nl_binary_4 = nl_int_4_1 == -1 ? 0 : (int32_t)((intmax_t)nl_int_4_0 % (intmax_t)nl_int_4_1);
    return (int8_t)nl_binary_4;
}

static int8_t nl_fn_16(const int32_t nl_local_19)
{
    (void)nl_local_19;
    const int32_t nl_int_4_0 = nl_local_19;
    const int32_t nl_int_4_1 = ((int32_t)(-INTMAX_C(0) - INTMAX_C(1)));
    const int32_t nl_binary_4 = nl_int_4_1 == -1 ? 0 : (int32_t)((intmax_t)nl_int_4_0 % (intmax_t)nl_int_4_1);
    return (int8_t)nl_binary_4;
}

static void nl_fn_11(void)
{
    const uint8_t nl_actual_2_0 = 255;
    const uint8_t nl_call_2 = nl_fn_10(nl_actual_2_0);
    const uint8_t nl_local_2 = nl_call_2;
    (void)nl_local_2;
    const uint8_t nl_actual_6_0 = 9;
    const uint8_t nl_call_6 = nl_fn_13(nl_actual_6_0);
    const uint8_t nl_local_6 = nl_call_6;
    (void)nl_local_6;
    const uint8_t nl_actual_10_0 = 255;
    const uint8_t nl_call_10 = nl_fn_13(nl_actual_10_0);
    const uint8_t nl_local_10 = nl_call_10;
    (void)nl_local_10;
    const size_t nl_actual_14_0 = ((size_t)UINTMAX_C(257));
    const uint8_t nl_call_14 = nl_fn_12(nl_actual_14_0);
    const uint8_t nl_local_12 = nl_call_14;
    (void)nl_local_12;
    const int8_t nl_actual_18_0 = ((int8_t)(-INTMAX_C(126) - INTMAX_C(1)));
    const int8_t nl_call_18 = nl_fn_14(nl_actual_18_0);
    const int8_t nl_local_14 = nl_call_18;
    (void)nl_local_14;
    const int32_t nl_actual_22_0 = ((int32_t)(-INTMAX_C(14) - INTMAX_C(1)));
    const int8_t nl_call_22 = nl_fn_15(nl_actual_22_0);
    const int8_t nl_local_16 = nl_call_22;
    (void)nl_local_16;
    const int32_t nl_actual_26_0 = ((int32_t)UINTMAX_C(15));
    const int8_t nl_call_26 = nl_fn_15(nl_actual_26_0);
    const int8_t nl_local_18 = nl_call_26;
    (void)nl_local_18;
    const int32_t nl_actual_30_0 = ((int32_t)(-INTMAX_C(2147483647) - INTMAX_C(1)));
    const int8_t nl_call_30 = nl_fn_16(nl_actual_30_0);
    const int8_t nl_local_20 = nl_call_30;
    (void)nl_local_20;
    const uint8_t nl_int_36_0 = nl_local_2;
    const uint8_t nl_int_36_1 = 127;
    const _Bool nl_binary_36 = (_Bool)((uintmax_t)nl_int_36_0 == (uintmax_t)nl_int_36_1);
    if (!(nl_binary_36)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_41_0 = nl_local_6;
    const uint8_t nl_int_41_1 = 2;
    const _Bool nl_binary_41 = (_Bool)((uintmax_t)nl_int_41_0 == (uintmax_t)nl_int_41_1);
    if (!(nl_binary_41)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_46_0 = nl_local_10;
    const uint8_t nl_int_46_1 = 3;
    const _Bool nl_binary_46 = (_Bool)((uintmax_t)nl_int_46_0 == (uintmax_t)nl_int_46_1);
    if (!(nl_binary_46)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_51_0 = nl_local_12;
    const uint8_t nl_int_51_1 = 5;
    const _Bool nl_binary_51 = (_Bool)((uintmax_t)nl_int_51_0 == (uintmax_t)nl_int_51_1);
    if (!(nl_binary_51)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const int8_t nl_int_56_0 = nl_local_14;
    const int8_t nl_int_56_1 = ((int8_t)UINTMAX_C(63));
    const _Bool nl_binary_56 = (_Bool)((intmax_t)nl_int_56_0 == (intmax_t)nl_int_56_1);
    if (!(nl_binary_56)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const int8_t nl_int_61_0 = nl_local_16;
    const int8_t nl_int_61_1 = ((int8_t)(-INTMAX_C(0) - INTMAX_C(1)));
    const _Bool nl_binary_61 = (_Bool)((intmax_t)nl_int_61_0 == (intmax_t)nl_int_61_1);
    if (!(nl_binary_61)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const int8_t nl_int_66_0 = nl_local_18;
    const int8_t nl_int_66_1 = ((int8_t)UINTMAX_C(1));
    const _Bool nl_binary_66 = (_Bool)((intmax_t)nl_int_66_0 == (intmax_t)nl_int_66_1);
    if (!(nl_binary_66)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const int8_t nl_int_71_0 = nl_local_20;
    const int8_t nl_int_71_1 = ((int8_t)UINTMAX_C(0));
    const _Bool nl_binary_71 = (_Bool)((intmax_t)nl_int_71_0 == (intmax_t)nl_int_71_1);
    if (!(nl_binary_71)) {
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
