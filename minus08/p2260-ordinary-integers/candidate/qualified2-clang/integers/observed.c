#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
_Static_assert(UINT16_MAX == 65535 && sizeof(uint16_t) == 2 && _Alignof(uint16_t) == 2, "NewLang requires the checked u16 target layout");
static _Bool nl_fn_11(const int16_t nl_local_1, const int16_t nl_local_2);
static uint8_t nl_fn_13(const _Bool nl_local_3, const uint8_t nl_local_4);
static uint32_t nl_fn_10(const uint32_t nl_local_15);
static uint8_t nl_fn_14(const uint8_t nl_local_25, const uint8_t nl_local_26);
static void nl_fn_12(void);

static _Bool nl_fn_11(const int16_t nl_local_1, const int16_t nl_local_2)
{
    (void)nl_local_1;
    (void)nl_local_2;
    const int16_t nl_int_4_0 = nl_local_1;
    const int16_t nl_int_4_1 = nl_local_2;
    const _Bool nl_binary_4 = (_Bool)((intmax_t)nl_int_4_0 < (intmax_t)nl_int_4_1);
    return nl_binary_4;
}

static uint8_t nl_fn_13(const _Bool nl_local_3, const uint8_t nl_local_4)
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

static uint32_t nl_fn_10(const uint32_t nl_local_15)
{
    (void)nl_local_15;
    return nl_local_15;
}

static uint8_t nl_fn_14(const uint8_t nl_local_25, const uint8_t nl_local_26)
{
    (void)nl_local_25;
    (void)nl_local_26;
    const uint8_t nl_int_4_0 = nl_local_25;
    const uint8_t nl_int_4_1 = nl_local_26;
    const uint8_t nl_binary_4 = (uint8_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
    return nl_binary_4;
}

static void nl_fn_12(void)
{
    const int16_t nl_actual_3_0 = ((int16_t)(-INTMAX_C(32767) - INTMAX_C(1)));
    const int16_t nl_actual_3_1 = ((int16_t)UINTMAX_C(32767));
    const _Bool nl_call_3 = nl_fn_11(nl_actual_3_0, nl_actual_3_1);
    const _Bool nl_actual_2_0 = nl_call_3;
    const uint8_t nl_actual_2_1 = 37;
    const uint8_t nl_call_2 = nl_fn_13(nl_actual_2_0, nl_actual_2_1);
    const uint8_t nl_local_6 = nl_call_2;
    if (nl_local_6 != 37) abort();
    (void)nl_local_6;
    const uint16_t nl_int_12_0 = ((uint16_t)UINT16_C(200));
    const uint16_t nl_int_12_1 = ((uint16_t)UINT16_C(200));
    const _Bool nl_binary_12 = (_Bool)((uintmax_t)nl_int_12_0 >= (uintmax_t)nl_int_12_1);
    const _Bool nl_actual_9_0 = nl_binary_12;
    const uint8_t nl_actual_9_1 = 19;
    const uint8_t nl_call_9 = nl_fn_13(nl_actual_9_0, nl_actual_9_1);
    const uint8_t nl_local_10 = nl_call_9;
    if (nl_local_10 != 61) abort();
    (void)nl_local_10;
    const uint8_t nl_int_19_0 = 8;
    const uint8_t nl_int_19_1 = 9;
    const _Bool nl_binary_19 = (_Bool)((uintmax_t)nl_int_19_0 > (uintmax_t)nl_int_19_1);
    const _Bool nl_actual_16_0 = nl_binary_19;
    const uint8_t nl_actual_16_1 = 19;
    const uint8_t nl_call_16 = nl_fn_13(nl_actual_16_0, nl_actual_16_1);
    const uint8_t nl_local_14 = nl_call_16;
    if (nl_local_14 != 19) abort();
    (void)nl_local_14;
    const uint32_t nl_actual_23_0 = ((uint32_t)UINTMAX_C(4294967295));
    const uint32_t nl_call_23 = nl_fn_10(nl_actual_23_0);
    const uint32_t nl_int_26_0 = nl_call_23;
    const uint32_t nl_int_26_1 = ((uint32_t)UINTMAX_C(4294967295));
    const _Bool nl_binary_26 = (_Bool)((uintmax_t)nl_int_26_0 == (uintmax_t)nl_int_26_1);
    const _Bool nl_local_16 = nl_binary_26;
    if (nl_local_16 != 1) abort();
    (void)nl_local_16;
    const uint64_t nl_int_31_0 = ((uint64_t)UINTMAX_C(18446744073709551615));
    const uint64_t nl_int_31_1 = ((uint64_t)UINTMAX_C(0));
    const _Bool nl_binary_31 = (_Bool)((uintmax_t)nl_int_31_0 != (uintmax_t)nl_int_31_1);
    const _Bool nl_local_17 = nl_binary_31;
    if (nl_local_17 != 1) abort();
    (void)nl_local_17;
    const int32_t nl_int_36_0 = ((int32_t)(-INTMAX_C(2147483647) - INTMAX_C(1)));
    const int32_t nl_int_36_1 = ((int32_t)(-INTMAX_C(2147483646) - INTMAX_C(1)));
    const _Bool nl_binary_36 = (_Bool)((intmax_t)nl_int_36_0 <= (intmax_t)nl_int_36_1);
    const _Bool nl_local_18 = nl_binary_36;
    if (nl_local_18 != 1) abort();
    (void)nl_local_18;
    const int8_t nl_int_41_0 = ((int8_t)(-INTMAX_C(127) - INTMAX_C(1)));
    const int8_t nl_int_41_1 = ((int8_t)UINTMAX_C(2));
    const int8_t nl_binary_41 = (int8_t)((intmax_t)nl_int_41_0 + (intmax_t)nl_int_41_1);
    const int8_t nl_local_19 = nl_binary_41;
    if (nl_local_19 != -126) abort();
    (void)nl_local_19;
    const int8_t nl_int_46_0 = ((int8_t)(-INTMAX_C(16) - INTMAX_C(1)));
    const int8_t nl_int_46_1 = ((int8_t)UINTMAX_C(5));
    const int8_t nl_binary_46 = (int8_t)((intmax_t)nl_int_46_0 / (intmax_t)nl_int_46_1);
    const int8_t nl_local_20 = nl_binary_46;
    if (nl_local_20 != -3) abort();
    (void)nl_local_20;
    const int8_t nl_int_51_0 = ((int8_t)(-INTMAX_C(16) - INTMAX_C(1)));
    const int8_t nl_int_51_1 = ((int8_t)UINTMAX_C(5));
    const int8_t nl_binary_51 = nl_int_51_1 == -1 ? 0 : (int8_t)((intmax_t)nl_int_51_0 % (intmax_t)nl_int_51_1);
    const int8_t nl_local_21 = nl_binary_51;
    if (nl_local_21 != -2) abort();
    (void)nl_local_21;
    const int64_t nl_int_56_0 = ((int64_t)(-INTMAX_C(9223372036854775807) - INTMAX_C(1)));
    const int64_t nl_int_56_1 = ((int64_t)(-INTMAX_C(0) - INTMAX_C(1)));
    const int64_t nl_binary_56 = nl_int_56_1 == -1 ? 0 : (int64_t)((intmax_t)nl_int_56_0 % (intmax_t)nl_int_56_1);
    const int64_t nl_local_22 = nl_binary_56;
    if (nl_local_22 != 0) abort();
    (void)nl_local_22;
    const uint16_t nl_int_61_0 = ((uint16_t)UINT16_C(255));
    const uint16_t nl_int_61_1 = ((uint16_t)UINT16_C(257));
    const uint16_t nl_binary_61 = (uint16_t)((uintmax_t)nl_int_61_0 * (uintmax_t)nl_int_61_1);
    const uint16_t nl_local_23 = nl_binary_61;
    if (nl_local_23 != 65535) abort();
    (void)nl_local_23;
    const uint64_t nl_int_66_0 = ((uint64_t)UINTMAX_C(18446744073709551615));
    const uint64_t nl_int_66_1 = ((uint64_t)UINTMAX_C(18446744073709551614));
    const uint64_t nl_binary_66 = (uint64_t)((uintmax_t)nl_int_66_0 - (uintmax_t)nl_int_66_1);
    const uint64_t nl_local_24 = nl_binary_66;
    if (nl_local_24 != 1) abort();
    (void)nl_local_24;
    const uint8_t nl_actual_69_0 = ((uint8_t)UINTMAX_C(247));
    const uint8_t nl_actual_69_1 = ((uint8_t)UINTMAX_C(18));
    const uint8_t nl_call_69 = nl_fn_14(nl_actual_69_0, nl_actual_69_1);
    const uint8_t nl_local_27 = nl_call_69;
    (void)nl_local_27;
    const uint8_t nl_actual_74_0 = nl_local_27;
    const uint8_t nl_actual_74_1 = ((uint8_t)UINTMAX_C(18));
    const uint8_t nl_call_74 = nl_fn_14(nl_actual_74_0, nl_actual_74_1);
    const uint8_t nl_local_30 = nl_call_74;
    if (nl_local_30 != 27) abort();
    (void)nl_local_30;
    const uint16_t nl_int_81_0 = ((uint16_t)UINTMAX_C(0));
    const uint16_t nl_int_81_1 = ((uint16_t)UINTMAX_C(1));
    const uint16_t nl_binary_81 = (uint16_t)((uintmax_t)nl_int_81_0 - (uintmax_t)nl_int_81_1);
    const uint16_t nl_local_31 = nl_binary_81;
    if (nl_local_31 != 65535) abort();
    (void)nl_local_31;
    const uint32_t nl_int_86_0 = ((uint32_t)UINTMAX_C(4294967295));
    const uint32_t nl_int_86_1 = ((uint32_t)UINTMAX_C(4294967295));
    const uint32_t nl_binary_86 = (uint32_t)((uintmax_t)nl_int_86_0 * (uintmax_t)nl_int_86_1);
    const uint32_t nl_local_32 = nl_binary_86;
    if (nl_local_32 != 1) abort();
    (void)nl_local_32;
    const uint64_t nl_int_91_0 = ((uint64_t)UINTMAX_C(18446744073709551615));
    const uint64_t nl_int_91_1 = ((uint64_t)UINTMAX_C(3));
    const uint64_t nl_binary_91 = (uint64_t)((uintmax_t)nl_int_91_0 + (uintmax_t)nl_int_91_1);
    const uint64_t nl_local_33 = nl_binary_91;
    if (nl_local_33 != 2) abort();
    (void)nl_local_33;
    const uint8_t nl_int_96_0 = nl_local_30;
    const uint8_t nl_int_96_1 = ((uint8_t)UINTMAX_C(27));
    const _Bool nl_binary_96 = (_Bool)((uintmax_t)nl_int_96_0 == (uintmax_t)nl_int_96_1);
    const _Bool nl_local_34 = nl_binary_96;
    if (nl_local_34 != 1) abort();
    (void)nl_local_34;
    (void)nl_local_6;
    (void)nl_local_10;
    (void)nl_local_14;
    (void)nl_local_16;
    (void)nl_local_17;
    (void)nl_local_18;
    (void)nl_local_19;
    (void)nl_local_20;
    (void)nl_local_21;
    (void)nl_local_22;
    (void)nl_local_23;
    (void)nl_local_24;
    (void)nl_local_30;
    (void)nl_local_31;
    (void)nl_local_32;
    (void)nl_local_33;
    (void)nl_local_34;
    return;
}

int main(void)
{
    nl_fn_12();
    return 0;
}
