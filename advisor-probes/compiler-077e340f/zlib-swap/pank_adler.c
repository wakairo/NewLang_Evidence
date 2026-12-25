#include <string.h>
#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
typedef struct { uint8_t elements[40]; } nl_type_13;
_Static_assert(sizeof(nl_type_13) == 40 && _Alignof(nl_type_13) == 1, "NewLang Array target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_6;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_6;
typedef struct { uint8_t tag; union { nl_read_span_type_6 some; }; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 24 && _Alignof(nl_type_12) == 8 && offsetof(nl_type_12, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_12, some) == 8 && sizeof(nl_read_span_type_6) == 16 && _Alignof(nl_read_span_type_6) == 8, "NewLang payload target layout");
static uint64_t nl_fn_13(const uint64_t nl_local_19, const uint64_t nl_local_20);
static uint64_t nl_fn_15(const nl_read_span_type_6 nl_local_12, const size_t nl_local_13, const uint64_t nl_local_14, const uint64_t nl_local_15);
static uint64_t nl_fn_12(const nl_read_span_type_6 nl_local_12, const uint64_t nl_local_13, const uint64_t nl_local_14);
static uint64_t nl_fn_14(const nl_read_span_type_6 nl_local_7, const uint64_t nl_local_8);
static uint64_t nl_fn_11(const uint64_t nl_local_4, const nl_type_12 nl_local_5);
static uint64_t nl_fn_10(const uint64_t nl_local_2, const nl_type_12 nl_local_3);
static void nl_fn_16(void);

static uint64_t nl_fn_13(const uint64_t nl_local_19, const uint64_t nl_local_20)
{
    (void)nl_local_19;
    (void)nl_local_20;
    const uint64_t nl_int_4_0 = nl_local_19;
    const uint64_t nl_int_4_1 = ((uint64_t)UINTMAX_C(65521));
    const uint64_t nl_binary_4 = (uint64_t)((uintmax_t)nl_int_4_0 % (uintmax_t)nl_int_4_1);
    const uint64_t nl_local_21 = nl_binary_4;
    (void)nl_local_21;
    const uint64_t nl_int_9_0 = nl_local_20;
    const uint64_t nl_int_9_1 = ((uint64_t)UINTMAX_C(65521));
    const uint64_t nl_binary_9 = (uint64_t)((uintmax_t)nl_int_9_0 % (uintmax_t)nl_int_9_1);
    const uint64_t nl_local_22 = nl_binary_9;
    (void)nl_local_22;
    const uint64_t nl_int_14_0 = nl_local_22;
    const uint64_t nl_int_14_1 = ((uint64_t)UINTMAX_C(65536));
    const uint64_t nl_binary_14 = (uint64_t)((uintmax_t)nl_int_14_0 * (uintmax_t)nl_int_14_1);
    const uint64_t nl_local_23 = nl_binary_14;
    (void)nl_local_23;
    const uint64_t nl_int_19_0 = nl_local_21;
    const uint64_t nl_int_19_1 = nl_local_23;
    const uint64_t nl_binary_19 = (uint64_t)((uintmax_t)nl_int_19_0 + (uintmax_t)nl_int_19_1);
    return nl_binary_19;
}

static uint64_t nl_fn_15(const nl_read_span_type_6 nl_local_12, const size_t nl_local_13, const uint64_t nl_local_14, const uint64_t nl_local_15)
{
    (void)nl_local_12;
    (void)nl_local_13;
    (void)nl_local_14;
    (void)nl_local_15;
    size_t nl_loop_carry_5 = nl_local_13;
    uint64_t nl_loop_carry_5_1 = nl_local_14;
    uint64_t nl_loop_carry_5_2 = nl_local_15;
    for (;;) {
        const size_t nl_local_16 = nl_loop_carry_5;
        (void)nl_local_16;
        const uint64_t nl_local_17 = nl_loop_carry_5_1;
        (void)nl_local_17;
        const uint64_t nl_local_18 = nl_loop_carry_5_2;
        (void)nl_local_18;
        const size_t nl_int_5_0 = nl_local_16;
        const nl_read_span_type_6 nl_actual_4_0 = nl_local_12;
        const size_t nl_span_length_4 = nl_actual_4_0.length;
        const size_t nl_int_5_1 = nl_span_length_4;
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
        if (nl_binary_5) {
            const uint64_t nl_int_4_0 = nl_local_17;
            const uint64_t nl_int_4_1 = ((uint64_t)UINTMAX_C(4294967295));
            const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 > (uintmax_t)nl_int_4_1);
            uint64_t nl_if_value_3_5;
            if (nl_binary_4) {
                const uint64_t nl_int_4_0 = nl_local_17;
                const uint64_t nl_int_4_1 = ((uint64_t)UINTMAX_C(65521));
                const uint64_t nl_binary_4 = (uint64_t)((uintmax_t)nl_int_4_0 % (uintmax_t)nl_int_4_1);
                nl_if_value_3_5 = nl_binary_4;
            } else {
                nl_if_value_3_5 = nl_local_17;
            }
            const uint64_t nl_local_19 = nl_if_value_3_5;
            (void)nl_local_19;
            const uint64_t nl_int_10_0 = nl_local_18;
            const uint64_t nl_int_10_1 = ((uint64_t)UINTMAX_C(4294967295));
            const _Bool nl_binary_10 = (_Bool)((uintmax_t)nl_int_10_0 > (uintmax_t)nl_int_10_1);
            uint64_t nl_if_value_3_11;
            if (nl_binary_10) {
                const uint64_t nl_int_4_0 = nl_local_18;
                const uint64_t nl_int_4_1 = ((uint64_t)UINTMAX_C(65521));
                const uint64_t nl_binary_4 = (uint64_t)((uintmax_t)nl_int_4_0 % (uintmax_t)nl_int_4_1);
                nl_if_value_3_11 = nl_binary_4;
            } else {
                nl_if_value_3_11 = nl_local_18;
            }
            const uint64_t nl_local_20 = nl_if_value_3_11;
            (void)nl_local_20;
            const nl_read_span_type_6 nl_actual_16_0 = nl_local_12;
            const size_t nl_actual_16_1 = nl_local_16;
            const uint8_t *const nl_span_16 = nl_actual_16_0.data + nl_actual_16_1;
            (void)nl_span_16;
            const uint8_t nl_read_17 = *nl_span_16;
            const uint64_t nl_local_21 = (uint64_t)nl_read_17;
            (void)nl_local_21;
            const uint64_t nl_int_23_0 = nl_local_19;
            const uint64_t nl_int_23_1 = nl_local_21;
            const uint64_t nl_binary_23 = (uint64_t)((uintmax_t)nl_int_23_0 + (uintmax_t)nl_int_23_1);
            const uint64_t nl_local_22 = nl_binary_23;
            (void)nl_local_22;
            const uint64_t nl_int_28_0 = nl_local_20;
            const uint64_t nl_int_28_1 = nl_local_22;
            const uint64_t nl_binary_28 = (uint64_t)((uintmax_t)nl_int_28_0 + (uintmax_t)nl_int_28_1);
            const uint64_t nl_local_23 = nl_binary_28;
            (void)nl_local_23;
            const size_t nl_int_33_0 = nl_local_16;
            const size_t nl_int_33_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_33 = (size_t)((uintmax_t)nl_int_33_0 + (uintmax_t)nl_int_33_1);
            const size_t nl_loop_next_36_0 = nl_binary_33;
            const uint64_t nl_loop_next_36_1 = nl_local_22;
            const uint64_t nl_loop_next_36_2 = nl_local_23;
            nl_loop_carry_5 = nl_loop_next_36_0;
            nl_loop_carry_5_1 = nl_loop_next_36_1;
            nl_loop_carry_5_2 = nl_loop_next_36_2;
            continue;
        } else {
            const uint64_t nl_actual_2_0 = nl_local_17;
            const uint64_t nl_actual_2_1 = nl_local_18;
            const uint64_t nl_call_2 = nl_fn_13(nl_actual_2_0, nl_actual_2_1);
            return nl_call_2;
        }
    }
}

static uint64_t nl_fn_12(const nl_read_span_type_6 nl_local_12, const uint64_t nl_local_13, const uint64_t nl_local_14)
{
    (void)nl_local_12;
    (void)nl_local_13;
    (void)nl_local_14;
    size_t nl_loop_carry_5 = ((size_t)UINTMAX_C(0));
    uint64_t nl_loop_carry_5_1 = nl_local_13;
    uint64_t nl_loop_carry_5_2 = nl_local_14;
    for (;;) {
        const size_t nl_local_15 = nl_loop_carry_5;
        (void)nl_local_15;
        const uint64_t nl_local_16 = nl_loop_carry_5_1;
        (void)nl_local_16;
        const uint64_t nl_local_17 = nl_loop_carry_5_2;
        (void)nl_local_17;
        const size_t nl_int_5_0 = nl_local_15;
        const nl_read_span_type_6 nl_actual_4_0 = nl_local_12;
        const size_t nl_span_length_4 = nl_actual_4_0.length;
        const size_t nl_int_5_1 = nl_span_length_4;
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 > (uintmax_t)nl_int_5_1);
        if (nl_binary_5) {
            return ((uint64_t)UINTMAX_C(0));
        } else {
        }
        const nl_read_span_type_6 nl_actual_11_0 = nl_local_12;
        const size_t nl_span_length_11 = nl_actual_11_0.length;
        const size_t nl_int_13_0 = nl_span_length_11;
        const size_t nl_int_13_1 = nl_local_15;
        const size_t nl_binary_13 = (size_t)((uintmax_t)nl_int_13_0 - (uintmax_t)nl_int_13_1);
        const size_t nl_local_18 = nl_binary_13;
        (void)nl_local_18;
        const _Bool nl_binary_18 = nl_local_18 >= ((size_t)UINTMAX_C(16));
        if (nl_binary_18) {
            const uint64_t nl_int_4_0 = nl_local_16;
            const uint64_t nl_int_4_1 = ((uint64_t)UINTMAX_C(4294967295));
            const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 > (uintmax_t)nl_int_4_1);
            uint64_t nl_if_value_3_5;
            if (nl_binary_4) {
                const uint64_t nl_int_4_0 = nl_local_16;
                const uint64_t nl_int_4_1 = ((uint64_t)UINTMAX_C(65521));
                const uint64_t nl_binary_4 = (uint64_t)((uintmax_t)nl_int_4_0 % (uintmax_t)nl_int_4_1);
                nl_if_value_3_5 = nl_binary_4;
            } else {
                nl_if_value_3_5 = nl_local_16;
            }
            const uint64_t nl_local_19 = nl_if_value_3_5;
            (void)nl_local_19;
            const uint64_t nl_int_10_0 = nl_local_17;
            const uint64_t nl_int_10_1 = ((uint64_t)UINTMAX_C(4294967295));
            const _Bool nl_binary_10 = (_Bool)((uintmax_t)nl_int_10_0 > (uintmax_t)nl_int_10_1);
            uint64_t nl_if_value_3_11;
            if (nl_binary_10) {
                const uint64_t nl_int_4_0 = nl_local_17;
                const uint64_t nl_int_4_1 = ((uint64_t)UINTMAX_C(65521));
                const uint64_t nl_binary_4 = (uint64_t)((uintmax_t)nl_int_4_0 % (uintmax_t)nl_int_4_1);
                nl_if_value_3_11 = nl_binary_4;
            } else {
                nl_if_value_3_11 = nl_local_17;
            }
            const uint64_t nl_local_20 = nl_if_value_3_11;
            (void)nl_local_20;
            const nl_read_span_type_6 nl_actual_16_0 = nl_local_12;
            const size_t nl_actual_16_1 = nl_local_15;
            const uint8_t *const nl_span_16 = nl_actual_16_0.data + nl_actual_16_1;
            (void)nl_span_16;
            const uint8_t nl_read_17 = *nl_span_16;
            const uint64_t nl_local_21 = (uint64_t)nl_read_17;
            (void)nl_local_21;
            const uint64_t nl_int_23_0 = nl_local_19;
            const uint64_t nl_int_23_1 = nl_local_21;
            const uint64_t nl_binary_23 = (uint64_t)((uintmax_t)nl_int_23_0 + (uintmax_t)nl_int_23_1);
            const uint64_t nl_local_22 = nl_binary_23;
            (void)nl_local_22;
            const uint64_t nl_int_28_0 = nl_local_20;
            const uint64_t nl_int_28_1 = nl_local_22;
            const uint64_t nl_binary_28 = (uint64_t)((uintmax_t)nl_int_28_0 + (uintmax_t)nl_int_28_1);
            const uint64_t nl_local_23 = nl_binary_28;
            (void)nl_local_23;
            const size_t nl_int_33_0 = nl_local_15;
            const size_t nl_int_33_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_33 = (size_t)((uintmax_t)nl_int_33_0 + (uintmax_t)nl_int_33_1);
            const size_t nl_local_24 = nl_binary_33;
            (void)nl_local_24;
            const nl_read_span_type_6 nl_actual_38_0 = nl_local_12;
            const size_t nl_actual_38_1 = nl_local_24;
            const uint8_t *const nl_span_38 = nl_actual_38_0.data + nl_actual_38_1;
            (void)nl_span_38;
            const uint8_t nl_read_39 = *nl_span_38;
            const uint64_t nl_local_25 = (uint64_t)nl_read_39;
            (void)nl_local_25;
            const uint64_t nl_int_45_0 = nl_local_22;
            const uint64_t nl_int_45_1 = nl_local_25;
            const uint64_t nl_binary_45 = (uint64_t)((uintmax_t)nl_int_45_0 + (uintmax_t)nl_int_45_1);
            const uint64_t nl_local_26 = nl_binary_45;
            (void)nl_local_26;
            const uint64_t nl_int_50_0 = nl_local_23;
            const uint64_t nl_int_50_1 = nl_local_26;
            const uint64_t nl_binary_50 = (uint64_t)((uintmax_t)nl_int_50_0 + (uintmax_t)nl_int_50_1);
            const uint64_t nl_local_27 = nl_binary_50;
            (void)nl_local_27;
            const size_t nl_int_55_0 = nl_local_15;
            const size_t nl_int_55_1 = ((size_t)UINTMAX_C(2));
            const size_t nl_binary_55 = (size_t)((uintmax_t)nl_int_55_0 + (uintmax_t)nl_int_55_1);
            const size_t nl_local_28 = nl_binary_55;
            (void)nl_local_28;
            const nl_read_span_type_6 nl_actual_60_0 = nl_local_12;
            const size_t nl_actual_60_1 = nl_local_28;
            const uint8_t *const nl_span_60 = nl_actual_60_0.data + nl_actual_60_1;
            (void)nl_span_60;
            const uint8_t nl_read_61 = *nl_span_60;
            const uint64_t nl_local_29 = (uint64_t)nl_read_61;
            (void)nl_local_29;
            const uint64_t nl_int_67_0 = nl_local_26;
            const uint64_t nl_int_67_1 = nl_local_29;
            const uint64_t nl_binary_67 = (uint64_t)((uintmax_t)nl_int_67_0 + (uintmax_t)nl_int_67_1);
            const uint64_t nl_local_30 = nl_binary_67;
            (void)nl_local_30;
            const uint64_t nl_int_72_0 = nl_local_27;
            const uint64_t nl_int_72_1 = nl_local_30;
            const uint64_t nl_binary_72 = (uint64_t)((uintmax_t)nl_int_72_0 + (uintmax_t)nl_int_72_1);
            const uint64_t nl_local_31 = nl_binary_72;
            (void)nl_local_31;
            const size_t nl_int_77_0 = nl_local_15;
            const size_t nl_int_77_1 = ((size_t)UINTMAX_C(3));
            const size_t nl_binary_77 = (size_t)((uintmax_t)nl_int_77_0 + (uintmax_t)nl_int_77_1);
            const size_t nl_local_32 = nl_binary_77;
            (void)nl_local_32;
            const nl_read_span_type_6 nl_actual_82_0 = nl_local_12;
            const size_t nl_actual_82_1 = nl_local_32;
            const uint8_t *const nl_span_82 = nl_actual_82_0.data + nl_actual_82_1;
            (void)nl_span_82;
            const uint8_t nl_read_83 = *nl_span_82;
            const uint64_t nl_local_33 = (uint64_t)nl_read_83;
            (void)nl_local_33;
            const uint64_t nl_int_89_0 = nl_local_30;
            const uint64_t nl_int_89_1 = nl_local_33;
            const uint64_t nl_binary_89 = (uint64_t)((uintmax_t)nl_int_89_0 + (uintmax_t)nl_int_89_1);
            const uint64_t nl_local_34 = nl_binary_89;
            (void)nl_local_34;
            const uint64_t nl_int_94_0 = nl_local_31;
            const uint64_t nl_int_94_1 = nl_local_34;
            const uint64_t nl_binary_94 = (uint64_t)((uintmax_t)nl_int_94_0 + (uintmax_t)nl_int_94_1);
            const uint64_t nl_local_35 = nl_binary_94;
            (void)nl_local_35;
            const size_t nl_int_99_0 = nl_local_15;
            const size_t nl_int_99_1 = ((size_t)UINTMAX_C(4));
            const size_t nl_binary_99 = (size_t)((uintmax_t)nl_int_99_0 + (uintmax_t)nl_int_99_1);
            const size_t nl_local_36 = nl_binary_99;
            (void)nl_local_36;
            const nl_read_span_type_6 nl_actual_104_0 = nl_local_12;
            const size_t nl_actual_104_1 = nl_local_36;
            const uint8_t *const nl_span_104 = nl_actual_104_0.data + nl_actual_104_1;
            (void)nl_span_104;
            const uint8_t nl_read_105 = *nl_span_104;
            const uint64_t nl_local_37 = (uint64_t)nl_read_105;
            (void)nl_local_37;
            const uint64_t nl_int_111_0 = nl_local_34;
            const uint64_t nl_int_111_1 = nl_local_37;
            const uint64_t nl_binary_111 = (uint64_t)((uintmax_t)nl_int_111_0 + (uintmax_t)nl_int_111_1);
            const uint64_t nl_local_38 = nl_binary_111;
            (void)nl_local_38;
            const uint64_t nl_int_116_0 = nl_local_35;
            const uint64_t nl_int_116_1 = nl_local_38;
            const uint64_t nl_binary_116 = (uint64_t)((uintmax_t)nl_int_116_0 + (uintmax_t)nl_int_116_1);
            const uint64_t nl_local_39 = nl_binary_116;
            (void)nl_local_39;
            const size_t nl_int_121_0 = nl_local_15;
            const size_t nl_int_121_1 = ((size_t)UINTMAX_C(5));
            const size_t nl_binary_121 = (size_t)((uintmax_t)nl_int_121_0 + (uintmax_t)nl_int_121_1);
            const size_t nl_local_40 = nl_binary_121;
            (void)nl_local_40;
            const nl_read_span_type_6 nl_actual_126_0 = nl_local_12;
            const size_t nl_actual_126_1 = nl_local_40;
            const uint8_t *const nl_span_126 = nl_actual_126_0.data + nl_actual_126_1;
            (void)nl_span_126;
            const uint8_t nl_read_127 = *nl_span_126;
            const uint64_t nl_local_41 = (uint64_t)nl_read_127;
            (void)nl_local_41;
            const uint64_t nl_int_133_0 = nl_local_38;
            const uint64_t nl_int_133_1 = nl_local_41;
            const uint64_t nl_binary_133 = (uint64_t)((uintmax_t)nl_int_133_0 + (uintmax_t)nl_int_133_1);
            const uint64_t nl_local_42 = nl_binary_133;
            (void)nl_local_42;
            const uint64_t nl_int_138_0 = nl_local_39;
            const uint64_t nl_int_138_1 = nl_local_42;
            const uint64_t nl_binary_138 = (uint64_t)((uintmax_t)nl_int_138_0 + (uintmax_t)nl_int_138_1);
            const uint64_t nl_local_43 = nl_binary_138;
            (void)nl_local_43;
            const size_t nl_int_143_0 = nl_local_15;
            const size_t nl_int_143_1 = ((size_t)UINTMAX_C(6));
            const size_t nl_binary_143 = (size_t)((uintmax_t)nl_int_143_0 + (uintmax_t)nl_int_143_1);
            const size_t nl_local_44 = nl_binary_143;
            (void)nl_local_44;
            const nl_read_span_type_6 nl_actual_148_0 = nl_local_12;
            const size_t nl_actual_148_1 = nl_local_44;
            const uint8_t *const nl_span_148 = nl_actual_148_0.data + nl_actual_148_1;
            (void)nl_span_148;
            const uint8_t nl_read_149 = *nl_span_148;
            const uint64_t nl_local_45 = (uint64_t)nl_read_149;
            (void)nl_local_45;
            const uint64_t nl_int_155_0 = nl_local_42;
            const uint64_t nl_int_155_1 = nl_local_45;
            const uint64_t nl_binary_155 = (uint64_t)((uintmax_t)nl_int_155_0 + (uintmax_t)nl_int_155_1);
            const uint64_t nl_local_46 = nl_binary_155;
            (void)nl_local_46;
            const uint64_t nl_int_160_0 = nl_local_43;
            const uint64_t nl_int_160_1 = nl_local_46;
            const uint64_t nl_binary_160 = (uint64_t)((uintmax_t)nl_int_160_0 + (uintmax_t)nl_int_160_1);
            const uint64_t nl_local_47 = nl_binary_160;
            (void)nl_local_47;
            const size_t nl_int_165_0 = nl_local_15;
            const size_t nl_int_165_1 = ((size_t)UINTMAX_C(7));
            const size_t nl_binary_165 = (size_t)((uintmax_t)nl_int_165_0 + (uintmax_t)nl_int_165_1);
            const size_t nl_local_48 = nl_binary_165;
            (void)nl_local_48;
            const nl_read_span_type_6 nl_actual_170_0 = nl_local_12;
            const size_t nl_actual_170_1 = nl_local_48;
            const uint8_t *const nl_span_170 = nl_actual_170_0.data + nl_actual_170_1;
            (void)nl_span_170;
            const uint8_t nl_read_171 = *nl_span_170;
            const uint64_t nl_local_49 = (uint64_t)nl_read_171;
            (void)nl_local_49;
            const uint64_t nl_int_177_0 = nl_local_46;
            const uint64_t nl_int_177_1 = nl_local_49;
            const uint64_t nl_binary_177 = (uint64_t)((uintmax_t)nl_int_177_0 + (uintmax_t)nl_int_177_1);
            const uint64_t nl_local_50 = nl_binary_177;
            (void)nl_local_50;
            const uint64_t nl_int_182_0 = nl_local_47;
            const uint64_t nl_int_182_1 = nl_local_50;
            const uint64_t nl_binary_182 = (uint64_t)((uintmax_t)nl_int_182_0 + (uintmax_t)nl_int_182_1);
            const uint64_t nl_local_51 = nl_binary_182;
            (void)nl_local_51;
            const size_t nl_int_187_0 = nl_local_15;
            const size_t nl_int_187_1 = ((size_t)UINTMAX_C(8));
            const size_t nl_binary_187 = (size_t)((uintmax_t)nl_int_187_0 + (uintmax_t)nl_int_187_1);
            const size_t nl_local_52 = nl_binary_187;
            (void)nl_local_52;
            const nl_read_span_type_6 nl_actual_192_0 = nl_local_12;
            const size_t nl_actual_192_1 = nl_local_52;
            const uint8_t *const nl_span_192 = nl_actual_192_0.data + nl_actual_192_1;
            (void)nl_span_192;
            const uint8_t nl_read_193 = *nl_span_192;
            const uint64_t nl_local_53 = (uint64_t)nl_read_193;
            (void)nl_local_53;
            const uint64_t nl_int_199_0 = nl_local_50;
            const uint64_t nl_int_199_1 = nl_local_53;
            const uint64_t nl_binary_199 = (uint64_t)((uintmax_t)nl_int_199_0 + (uintmax_t)nl_int_199_1);
            const uint64_t nl_local_54 = nl_binary_199;
            (void)nl_local_54;
            const uint64_t nl_int_204_0 = nl_local_51;
            const uint64_t nl_int_204_1 = nl_local_54;
            const uint64_t nl_binary_204 = (uint64_t)((uintmax_t)nl_int_204_0 + (uintmax_t)nl_int_204_1);
            const uint64_t nl_local_55 = nl_binary_204;
            (void)nl_local_55;
            const size_t nl_int_209_0 = nl_local_15;
            const size_t nl_int_209_1 = ((size_t)UINTMAX_C(9));
            const size_t nl_binary_209 = (size_t)((uintmax_t)nl_int_209_0 + (uintmax_t)nl_int_209_1);
            const size_t nl_local_56 = nl_binary_209;
            (void)nl_local_56;
            const nl_read_span_type_6 nl_actual_214_0 = nl_local_12;
            const size_t nl_actual_214_1 = nl_local_56;
            const uint8_t *const nl_span_214 = nl_actual_214_0.data + nl_actual_214_1;
            (void)nl_span_214;
            const uint8_t nl_read_215 = *nl_span_214;
            const uint64_t nl_local_57 = (uint64_t)nl_read_215;
            (void)nl_local_57;
            const uint64_t nl_int_221_0 = nl_local_54;
            const uint64_t nl_int_221_1 = nl_local_57;
            const uint64_t nl_binary_221 = (uint64_t)((uintmax_t)nl_int_221_0 + (uintmax_t)nl_int_221_1);
            const uint64_t nl_local_58 = nl_binary_221;
            (void)nl_local_58;
            const uint64_t nl_int_226_0 = nl_local_55;
            const uint64_t nl_int_226_1 = nl_local_58;
            const uint64_t nl_binary_226 = (uint64_t)((uintmax_t)nl_int_226_0 + (uintmax_t)nl_int_226_1);
            const uint64_t nl_local_59 = nl_binary_226;
            (void)nl_local_59;
            const size_t nl_int_231_0 = nl_local_15;
            const size_t nl_int_231_1 = ((size_t)UINTMAX_C(10));
            const size_t nl_binary_231 = (size_t)((uintmax_t)nl_int_231_0 + (uintmax_t)nl_int_231_1);
            const size_t nl_local_60 = nl_binary_231;
            (void)nl_local_60;
            const nl_read_span_type_6 nl_actual_236_0 = nl_local_12;
            const size_t nl_actual_236_1 = nl_local_60;
            const uint8_t *const nl_span_236 = nl_actual_236_0.data + nl_actual_236_1;
            (void)nl_span_236;
            const uint8_t nl_read_237 = *nl_span_236;
            const uint64_t nl_local_61 = (uint64_t)nl_read_237;
            (void)nl_local_61;
            const uint64_t nl_int_243_0 = nl_local_58;
            const uint64_t nl_int_243_1 = nl_local_61;
            const uint64_t nl_binary_243 = (uint64_t)((uintmax_t)nl_int_243_0 + (uintmax_t)nl_int_243_1);
            const uint64_t nl_local_62 = nl_binary_243;
            (void)nl_local_62;
            const uint64_t nl_int_248_0 = nl_local_59;
            const uint64_t nl_int_248_1 = nl_local_62;
            const uint64_t nl_binary_248 = (uint64_t)((uintmax_t)nl_int_248_0 + (uintmax_t)nl_int_248_1);
            const uint64_t nl_local_63 = nl_binary_248;
            (void)nl_local_63;
            const size_t nl_int_253_0 = nl_local_15;
            const size_t nl_int_253_1 = ((size_t)UINTMAX_C(11));
            const size_t nl_binary_253 = (size_t)((uintmax_t)nl_int_253_0 + (uintmax_t)nl_int_253_1);
            const size_t nl_local_64 = nl_binary_253;
            (void)nl_local_64;
            const nl_read_span_type_6 nl_actual_258_0 = nl_local_12;
            const size_t nl_actual_258_1 = nl_local_64;
            const uint8_t *const nl_span_258 = nl_actual_258_0.data + nl_actual_258_1;
            (void)nl_span_258;
            const uint8_t nl_read_259 = *nl_span_258;
            const uint64_t nl_local_65 = (uint64_t)nl_read_259;
            (void)nl_local_65;
            const uint64_t nl_int_265_0 = nl_local_62;
            const uint64_t nl_int_265_1 = nl_local_65;
            const uint64_t nl_binary_265 = (uint64_t)((uintmax_t)nl_int_265_0 + (uintmax_t)nl_int_265_1);
            const uint64_t nl_local_66 = nl_binary_265;
            (void)nl_local_66;
            const uint64_t nl_int_270_0 = nl_local_63;
            const uint64_t nl_int_270_1 = nl_local_66;
            const uint64_t nl_binary_270 = (uint64_t)((uintmax_t)nl_int_270_0 + (uintmax_t)nl_int_270_1);
            const uint64_t nl_local_67 = nl_binary_270;
            (void)nl_local_67;
            const size_t nl_int_275_0 = nl_local_15;
            const size_t nl_int_275_1 = ((size_t)UINTMAX_C(12));
            const size_t nl_binary_275 = (size_t)((uintmax_t)nl_int_275_0 + (uintmax_t)nl_int_275_1);
            const size_t nl_local_68 = nl_binary_275;
            (void)nl_local_68;
            const nl_read_span_type_6 nl_actual_280_0 = nl_local_12;
            const size_t nl_actual_280_1 = nl_local_68;
            const uint8_t *const nl_span_280 = nl_actual_280_0.data + nl_actual_280_1;
            (void)nl_span_280;
            const uint8_t nl_read_281 = *nl_span_280;
            const uint64_t nl_local_69 = (uint64_t)nl_read_281;
            (void)nl_local_69;
            const uint64_t nl_int_287_0 = nl_local_66;
            const uint64_t nl_int_287_1 = nl_local_69;
            const uint64_t nl_binary_287 = (uint64_t)((uintmax_t)nl_int_287_0 + (uintmax_t)nl_int_287_1);
            const uint64_t nl_local_70 = nl_binary_287;
            (void)nl_local_70;
            const uint64_t nl_int_292_0 = nl_local_67;
            const uint64_t nl_int_292_1 = nl_local_70;
            const uint64_t nl_binary_292 = (uint64_t)((uintmax_t)nl_int_292_0 + (uintmax_t)nl_int_292_1);
            const uint64_t nl_local_71 = nl_binary_292;
            (void)nl_local_71;
            const size_t nl_int_297_0 = nl_local_15;
            const size_t nl_int_297_1 = ((size_t)UINTMAX_C(13));
            const size_t nl_binary_297 = (size_t)((uintmax_t)nl_int_297_0 + (uintmax_t)nl_int_297_1);
            const size_t nl_local_72 = nl_binary_297;
            (void)nl_local_72;
            const nl_read_span_type_6 nl_actual_302_0 = nl_local_12;
            const size_t nl_actual_302_1 = nl_local_72;
            const uint8_t *const nl_span_302 = nl_actual_302_0.data + nl_actual_302_1;
            (void)nl_span_302;
            const uint8_t nl_read_303 = *nl_span_302;
            const uint64_t nl_local_73 = (uint64_t)nl_read_303;
            (void)nl_local_73;
            const uint64_t nl_int_309_0 = nl_local_70;
            const uint64_t nl_int_309_1 = nl_local_73;
            const uint64_t nl_binary_309 = (uint64_t)((uintmax_t)nl_int_309_0 + (uintmax_t)nl_int_309_1);
            const uint64_t nl_local_74 = nl_binary_309;
            (void)nl_local_74;
            const uint64_t nl_int_314_0 = nl_local_71;
            const uint64_t nl_int_314_1 = nl_local_74;
            const uint64_t nl_binary_314 = (uint64_t)((uintmax_t)nl_int_314_0 + (uintmax_t)nl_int_314_1);
            const uint64_t nl_local_75 = nl_binary_314;
            (void)nl_local_75;
            const size_t nl_int_319_0 = nl_local_15;
            const size_t nl_int_319_1 = ((size_t)UINTMAX_C(14));
            const size_t nl_binary_319 = (size_t)((uintmax_t)nl_int_319_0 + (uintmax_t)nl_int_319_1);
            const size_t nl_local_76 = nl_binary_319;
            (void)nl_local_76;
            const nl_read_span_type_6 nl_actual_324_0 = nl_local_12;
            const size_t nl_actual_324_1 = nl_local_76;
            const uint8_t *const nl_span_324 = nl_actual_324_0.data + nl_actual_324_1;
            (void)nl_span_324;
            const uint8_t nl_read_325 = *nl_span_324;
            const uint64_t nl_local_77 = (uint64_t)nl_read_325;
            (void)nl_local_77;
            const uint64_t nl_int_331_0 = nl_local_74;
            const uint64_t nl_int_331_1 = nl_local_77;
            const uint64_t nl_binary_331 = (uint64_t)((uintmax_t)nl_int_331_0 + (uintmax_t)nl_int_331_1);
            const uint64_t nl_local_78 = nl_binary_331;
            (void)nl_local_78;
            const uint64_t nl_int_336_0 = nl_local_75;
            const uint64_t nl_int_336_1 = nl_local_78;
            const uint64_t nl_binary_336 = (uint64_t)((uintmax_t)nl_int_336_0 + (uintmax_t)nl_int_336_1);
            const uint64_t nl_local_79 = nl_binary_336;
            (void)nl_local_79;
            const size_t nl_int_341_0 = nl_local_15;
            const size_t nl_int_341_1 = ((size_t)UINTMAX_C(15));
            const size_t nl_binary_341 = (size_t)((uintmax_t)nl_int_341_0 + (uintmax_t)nl_int_341_1);
            const size_t nl_local_80 = nl_binary_341;
            (void)nl_local_80;
            const nl_read_span_type_6 nl_actual_346_0 = nl_local_12;
            const size_t nl_actual_346_1 = nl_local_80;
            const uint8_t *const nl_span_346 = nl_actual_346_0.data + nl_actual_346_1;
            (void)nl_span_346;
            const uint8_t nl_read_347 = *nl_span_346;
            const uint64_t nl_local_81 = (uint64_t)nl_read_347;
            (void)nl_local_81;
            const uint64_t nl_int_353_0 = nl_local_78;
            const uint64_t nl_int_353_1 = nl_local_81;
            const uint64_t nl_binary_353 = (uint64_t)((uintmax_t)nl_int_353_0 + (uintmax_t)nl_int_353_1);
            const uint64_t nl_local_82 = nl_binary_353;
            (void)nl_local_82;
            const uint64_t nl_int_358_0 = nl_local_79;
            const uint64_t nl_int_358_1 = nl_local_82;
            const uint64_t nl_binary_358 = (uint64_t)((uintmax_t)nl_int_358_0 + (uintmax_t)nl_int_358_1);
            const uint64_t nl_local_83 = nl_binary_358;
            (void)nl_local_83;
            const size_t nl_int_363_0 = nl_local_15;
            const size_t nl_int_363_1 = ((size_t)UINTMAX_C(16));
            const size_t nl_binary_363 = (size_t)((uintmax_t)nl_int_363_0 + (uintmax_t)nl_int_363_1);
            const size_t nl_local_84 = nl_binary_363;
            (void)nl_local_84;
            const size_t nl_loop_next_369_0 = nl_local_84;
            const uint64_t nl_loop_next_369_1 = nl_local_82;
            const uint64_t nl_loop_next_369_2 = nl_local_83;
            nl_loop_carry_5 = nl_loop_next_369_0;
            nl_loop_carry_5_1 = nl_loop_next_369_1;
            nl_loop_carry_5_2 = nl_loop_next_369_2;
            continue;
        } else {
            const nl_read_span_type_6 nl_actual_2_0 = nl_local_12;
            const size_t nl_actual_2_1 = nl_local_15;
            const uint64_t nl_actual_2_2 = nl_local_16;
            const uint64_t nl_actual_2_3 = nl_local_17;
            const uint64_t nl_call_2 = nl_fn_15(nl_actual_2_0, nl_actual_2_1, nl_actual_2_2, nl_actual_2_3);
            return nl_call_2;
        }
    }
}

static uint64_t nl_fn_14(const nl_read_span_type_6 nl_local_7, const uint64_t nl_local_8)
{
    (void)nl_local_7;
    (void)nl_local_8;
    const uint64_t nl_int_4_0 = nl_local_8;
    const uint64_t nl_int_4_1 = ((uint64_t)UINTMAX_C(65536));
    const uint64_t nl_binary_4 = (uint64_t)((uintmax_t)nl_int_4_0 % (uintmax_t)nl_int_4_1);
    const uint64_t nl_local_9 = nl_binary_4;
    (void)nl_local_9;
    const uint64_t nl_int_9_0 = nl_local_8;
    const size_t nl_int_9_1 = ((size_t)UINTMAX_C(16));
    const uint64_t nl_binary_9 = (uint64_t)((uintmax_t)nl_int_9_0 >> (uintmax_t)nl_int_9_1);
    const uint64_t nl_local_10 = nl_binary_9;
    (void)nl_local_10;
    const uint64_t nl_int_14_0 = nl_local_10;
    const uint64_t nl_int_14_1 = ((uint64_t)UINTMAX_C(65536));
    const uint64_t nl_binary_14 = (uint64_t)((uintmax_t)nl_int_14_0 % (uintmax_t)nl_int_14_1);
    const uint64_t nl_local_11 = nl_binary_14;
    (void)nl_local_11;
    const nl_read_span_type_6 nl_actual_18_0 = nl_local_7;
    const size_t nl_span_length_18 = nl_actual_18_0.length;
    const size_t nl_int_20_0 = nl_span_length_18;
    const size_t nl_int_20_1 = ((size_t)UINTMAX_C(1));
    const _Bool nl_binary_20 = (_Bool)((uintmax_t)nl_int_20_0 == (uintmax_t)nl_int_20_1);
    if (nl_binary_20) {
        const nl_read_span_type_6 nl_actual_4_0 = nl_local_7;
        const size_t nl_actual_4_1 = ((size_t)UINTMAX_C(0));
        const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
        (void)nl_span_4;
        const uint8_t nl_read_5 = *nl_span_4;
        const uint64_t nl_local_12 = (uint64_t)nl_read_5;
        (void)nl_local_12;
        const uint64_t nl_int_11_0 = nl_local_9;
        const uint64_t nl_int_11_1 = nl_local_12;
        const uint64_t nl_binary_11 = (uint64_t)((uintmax_t)nl_int_11_0 + (uintmax_t)nl_int_11_1);
        const uint64_t nl_local_13 = nl_binary_11;
        (void)nl_local_13;
        const uint64_t nl_int_16_0 = nl_local_13;
        const uint64_t nl_int_16_1 = ((uint64_t)UINTMAX_C(65521));
        const _Bool nl_binary_16 = (_Bool)((uintmax_t)nl_int_16_0 >= (uintmax_t)nl_int_16_1);
        uint64_t nl_if_value_2_17;
        if (nl_binary_16) {
            const uint64_t nl_int_4_0 = nl_local_13;
            const uint64_t nl_int_4_1 = ((uint64_t)UINTMAX_C(65521));
            const uint64_t nl_binary_4 = (uint64_t)((uintmax_t)nl_int_4_0 - (uintmax_t)nl_int_4_1);
            nl_if_value_2_17 = nl_binary_4;
        } else {
            nl_if_value_2_17 = nl_local_13;
        }
        const uint64_t nl_local_14 = nl_if_value_2_17;
        (void)nl_local_14;
        const uint64_t nl_int_22_0 = nl_local_11;
        const uint64_t nl_int_22_1 = nl_local_14;
        const uint64_t nl_binary_22 = (uint64_t)((uintmax_t)nl_int_22_0 + (uintmax_t)nl_int_22_1);
        const uint64_t nl_local_15 = nl_binary_22;
        (void)nl_local_15;
        const uint64_t nl_int_27_0 = nl_local_15;
        const uint64_t nl_int_27_1 = ((uint64_t)UINTMAX_C(65521));
        const _Bool nl_binary_27 = (_Bool)((uintmax_t)nl_int_27_0 >= (uintmax_t)nl_int_27_1);
        uint64_t nl_if_value_2_28;
        if (nl_binary_27) {
            const uint64_t nl_int_4_0 = nl_local_15;
            const uint64_t nl_int_4_1 = ((uint64_t)UINTMAX_C(65521));
            const uint64_t nl_binary_4 = (uint64_t)((uintmax_t)nl_int_4_0 - (uintmax_t)nl_int_4_1);
            nl_if_value_2_28 = nl_binary_4;
        } else {
            nl_if_value_2_28 = nl_local_15;
        }
        const uint64_t nl_local_16 = nl_if_value_2_28;
        (void)nl_local_16;
        const uint64_t nl_int_33_0 = nl_local_16;
        const uint64_t nl_int_33_1 = ((uint64_t)UINTMAX_C(65536));
        const uint64_t nl_binary_33 = (uint64_t)((uintmax_t)nl_int_33_0 * (uintmax_t)nl_int_33_1);
        const uint64_t nl_local_17 = nl_binary_33;
        (void)nl_local_17;
        const uint64_t nl_int_38_0 = nl_local_14;
        const uint64_t nl_int_38_1 = nl_local_17;
        const uint64_t nl_binary_38 = (uint64_t)((uintmax_t)nl_int_38_0 + (uintmax_t)nl_int_38_1);
        return nl_binary_38;
    } else {
    }
    const nl_read_span_type_6 nl_actual_26_0 = nl_local_7;
    const size_t nl_span_length_26 = nl_actual_26_0.length;
    const size_t nl_int_28_0 = nl_span_length_26;
    const size_t nl_int_28_1 = ((size_t)UINTMAX_C(16));
    const _Bool nl_binary_28 = (_Bool)((uintmax_t)nl_int_28_0 < (uintmax_t)nl_int_28_1);
    if (nl_binary_28) {
        const nl_read_span_type_6 nl_actual_2_0 = nl_local_7;
        const size_t nl_actual_2_1 = ((size_t)UINTMAX_C(0));
        const uint64_t nl_actual_2_2 = nl_local_9;
        const uint64_t nl_actual_2_3 = nl_local_11;
        const uint64_t nl_call_2 = nl_fn_15(nl_actual_2_0, nl_actual_2_1, nl_actual_2_2, nl_actual_2_3);
        return nl_call_2;
    } else {
    }
    const nl_read_span_type_6 nl_actual_33_0 = nl_local_7;
    const uint64_t nl_actual_33_1 = nl_local_9;
    const uint64_t nl_actual_33_2 = nl_local_11;
    const uint64_t nl_call_33 = nl_fn_12(nl_actual_33_0, nl_actual_33_1, nl_actual_33_2);
    return nl_call_33;
}

static uint64_t nl_fn_11(const uint64_t nl_local_4, const nl_type_12 nl_local_5)
{
    (void)nl_local_4;
    (void)nl_local_5;
    const nl_type_12 nl_matched_1_3 = nl_local_5;
    uint64_t nl_match_value_1_3;
    switch (nl_matched_1_3.tag) {
    case 1: {
        nl_match_value_1_3 = ((uint64_t)UINTMAX_C(1));
        break;
    }
    case 2: {
        const nl_read_span_type_6 nl_local_6 = nl_matched_1_3.some;
        (void)nl_local_6;
        const nl_read_span_type_6 nl_actual_2_0 = nl_local_6;
        const uint64_t nl_actual_2_1 = nl_local_4;
        const uint64_t nl_call_2 = nl_fn_14(nl_actual_2_0, nl_actual_2_1);
        nl_match_value_1_3 = nl_call_2;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_3;
}

static uint64_t nl_fn_10(const uint64_t nl_local_2, const nl_type_12 nl_local_3)
{
    (void)nl_local_2;
    (void)nl_local_3;
    const uint64_t nl_actual_2_0 = nl_local_2;
    const nl_type_12 nl_actual_2_1 = nl_local_3;
    const uint64_t nl_call_2 = nl_fn_11(nl_actual_2_0, nl_actual_2_1);
    return nl_call_2;
}

static void nl_fn_16(void)
{
    const uint8_t nl_element_3 = 3;
    const uint8_t nl_element_4 = 10;
    const uint8_t nl_element_5 = 17;
    const uint8_t nl_element_6 = 24;
    const uint8_t nl_element_7 = 31;
    const uint8_t nl_element_8 = 38;
    const uint8_t nl_element_9 = 45;
    const uint8_t nl_element_10 = 52;
    const uint8_t nl_element_11 = 59;
    const uint8_t nl_element_12 = 66;
    const uint8_t nl_element_13 = 73;
    const uint8_t nl_element_14 = 80;
    const uint8_t nl_element_15 = 87;
    const uint8_t nl_element_16 = 94;
    const uint8_t nl_element_17 = 101;
    const uint8_t nl_element_18 = 108;
    const uint8_t nl_element_19 = 115;
    const uint8_t nl_element_20 = 122;
    const uint8_t nl_element_21 = 129;
    const uint8_t nl_element_22 = 136;
    const uint8_t nl_element_23 = 143;
    const uint8_t nl_element_24 = 150;
    const uint8_t nl_element_25 = 157;
    const uint8_t nl_element_26 = 164;
    const uint8_t nl_element_27 = 171;
    const uint8_t nl_element_28 = 178;
    const uint8_t nl_element_29 = 185;
    const uint8_t nl_element_30 = 192;
    const uint8_t nl_element_31 = 199;
    const uint8_t nl_element_32 = 206;
    const uint8_t nl_element_33 = 213;
    const uint8_t nl_element_34 = 220;
    const uint8_t nl_element_35 = 227;
    const uint8_t nl_element_36 = 234;
    const uint8_t nl_element_37 = 241;
    const uint8_t nl_element_38 = 248;
    const uint8_t nl_element_39 = 255;
    const uint8_t nl_element_40 = 6;
    const uint8_t nl_element_41 = 13;
    const uint8_t nl_element_42 = 20;
    const nl_type_13 nl_array_2 = { .elements = { nl_element_3, nl_element_4, nl_element_5, nl_element_6, nl_element_7, nl_element_8, nl_element_9, nl_element_10, nl_element_11, nl_element_12, nl_element_13, nl_element_14, nl_element_15, nl_element_16, nl_element_17, nl_element_18, nl_element_19, nl_element_20, nl_element_21, nl_element_22, nl_element_23, nl_element_24, nl_element_25, nl_element_26, nl_element_27, nl_element_28, nl_element_29, nl_element_30, nl_element_31, nl_element_32, nl_element_33, nl_element_34, nl_element_35, nl_element_36, nl_element_37, nl_element_38, nl_element_39, nl_element_40, nl_element_41, nl_element_42, } };
    const nl_type_13 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    const uint64_t nl_actual_45_0 = ((uint64_t)UINTMAX_C(300286872));
    nl_type_12 nl_result_47 = {.tag = 1};
    const nl_type_12 nl_actual_45_1 = nl_result_47;
    const uint64_t nl_call_45 = nl_fn_10(nl_actual_45_0, nl_actual_45_1);
    const uint64_t nl_local_6 = nl_call_45;
    (void)nl_local_6;
    const uint64_t nl_int_52_0 = nl_local_6;
    const uint64_t nl_int_52_1 = ((uint64_t)UINTMAX_C(1));
    const _Bool nl_binary_52 = (_Bool)((uintmax_t)nl_int_52_0 == (uintmax_t)nl_int_52_1);
    if (!(nl_binary_52)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint64_t nl_loan_result_55;
    {
        const nl_type_13 *const nl_local_7 = &nl_local_1;
        (void)nl_local_7;
        const uint64_t nl_actual_57_0 = ((uint64_t)UINTMAX_C(1));
        const nl_type_13 *const nl_actual_60_0 = nl_local_7;
        const nl_read_span_type_6 nl_span_60 = { nl_actual_60_0->elements, 40 };
        (void)nl_span_60;
        const nl_read_span_type_6 nl_actual_63_0 = nl_span_60;
        const size_t nl_actual_63_1 = ((size_t)UINTMAX_C(0));
        const size_t nl_actual_63_2 = ((size_t)UINTMAX_C(40));
        const nl_read_span_type_6 nl_span_63 = { nl_actual_63_2 ? nl_actual_63_0.data + nl_actual_63_1 : NULL, nl_actual_63_2 };
        (void)nl_span_63;
        nl_type_12 nl_result_64 = {.tag = 2, .some = nl_span_63};
        const nl_type_12 nl_actual_57_1 = nl_result_64;
        const uint64_t nl_call_57 = nl_fn_10(nl_actual_57_0, nl_actual_57_1);
        nl_loan_result_55 = nl_call_57;
    }
    const uint64_t nl_local_12 = nl_loan_result_55;
    (void)nl_local_12;
    const uint64_t nl_int_69_0 = nl_local_12;
    const uint64_t nl_int_69_1 = ((uint64_t)UINTMAX_C(659493581));
    const _Bool nl_binary_69 = (_Bool)((uintmax_t)nl_int_69_0 == (uintmax_t)nl_int_69_1);
    if (!(nl_binary_69)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint64_t nl_loan_result_72;
    {
        const nl_type_13 *const nl_local_13 = &nl_local_1;
        (void)nl_local_13;
        const uint64_t nl_actual_74_0 = ((uint64_t)UINTMAX_C(1));
        const nl_type_13 *const nl_actual_77_0 = nl_local_13;
        const nl_read_span_type_6 nl_span_77 = { nl_actual_77_0->elements, 40 };
        (void)nl_span_77;
        const nl_read_span_type_6 nl_actual_80_0 = nl_span_77;
        const size_t nl_actual_80_1 = ((size_t)UINTMAX_C(0));
        const size_t nl_actual_80_2 = ((size_t)UINTMAX_C(16));
        const nl_read_span_type_6 nl_span_80 = { nl_actual_80_2 ? nl_actual_80_0.data + nl_actual_80_1 : NULL, nl_actual_80_2 };
        (void)nl_span_80;
        nl_type_12 nl_result_81 = {.tag = 2, .some = nl_span_80};
        const nl_type_12 nl_actual_74_1 = nl_result_81;
        const uint64_t nl_call_74 = nl_fn_10(nl_actual_74_0, nl_actual_74_1);
        nl_loan_result_72 = nl_call_74;
    }
    const uint64_t nl_local_18 = nl_loan_result_72;
    (void)nl_local_18;
    const uint64_t nl_int_86_0 = nl_local_18;
    const uint64_t nl_int_86_1 = ((uint64_t)UINTMAX_C(339739513));
    const _Bool nl_binary_86 = (_Bool)((uintmax_t)nl_int_86_0 == (uintmax_t)nl_int_86_1);
    if (!(nl_binary_86)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint64_t nl_loan_result_89;
    {
        const nl_type_13 *const nl_local_19 = &nl_local_1;
        (void)nl_local_19;
        const uint64_t nl_actual_91_0 = ((uint64_t)UINTMAX_C(1));
        const nl_type_13 *const nl_actual_94_0 = nl_local_19;
        const nl_read_span_type_6 nl_span_94 = { nl_actual_94_0->elements, 40 };
        (void)nl_span_94;
        const nl_read_span_type_6 nl_actual_97_0 = nl_span_94;
        const size_t nl_actual_97_1 = ((size_t)UINTMAX_C(3));
        const size_t nl_actual_97_2 = ((size_t)UINTMAX_C(15));
        const nl_read_span_type_6 nl_span_97 = { nl_actual_97_2 ? nl_actual_97_0.data + nl_actual_97_1 : NULL, nl_actual_97_2 };
        (void)nl_span_97;
        nl_type_12 nl_result_98 = {.tag = 2, .some = nl_span_97};
        const nl_type_12 nl_actual_91_1 = nl_result_98;
        const uint64_t nl_call_91 = nl_fn_10(nl_actual_91_0, nl_actual_91_1);
        nl_loan_result_89 = nl_call_91;
    }
    const uint64_t nl_local_24 = nl_loan_result_89;
    (void)nl_local_24;
    const uint64_t nl_int_103_0 = nl_local_24;
    const uint64_t nl_int_103_1 = ((uint64_t)UINTMAX_C(446628936));
    const _Bool nl_binary_103 = (_Bool)((uintmax_t)nl_int_103_0 == (uintmax_t)nl_int_103_1);
    if (!(nl_binary_103)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint64_t nl_loan_result_106;
    {
        const nl_type_13 *const nl_local_25 = &nl_local_1;
        (void)nl_local_25;
        const uint64_t nl_actual_108_0 = ((uint64_t)UINTMAX_C(1));
        const nl_type_13 *const nl_actual_111_0 = nl_local_25;
        const nl_read_span_type_6 nl_span_111 = { nl_actual_111_0->elements, 40 };
        (void)nl_span_111;
        const nl_read_span_type_6 nl_actual_114_0 = nl_span_111;
        const size_t nl_actual_114_1 = ((size_t)UINTMAX_C(3));
        const size_t nl_actual_114_2 = ((size_t)UINTMAX_C(17));
        const nl_read_span_type_6 nl_span_114 = { nl_actual_114_2 ? nl_actual_114_0.data + nl_actual_114_1 : NULL, nl_actual_114_2 };
        (void)nl_span_114;
        nl_type_12 nl_result_115 = {.tag = 2, .some = nl_span_114};
        const nl_type_12 nl_actual_108_1 = nl_result_115;
        const uint64_t nl_call_108 = nl_fn_10(nl_actual_108_0, nl_actual_108_1);
        nl_loan_result_106 = nl_call_108;
    }
    const uint64_t nl_local_30 = nl_loan_result_106;
    (void)nl_local_30;
    const uint64_t nl_int_120_0 = nl_local_30;
    const uint64_t nl_int_120_1 = ((uint64_t)UINTMAX_C(616105297));
    const _Bool nl_binary_120 = (_Bool)((uintmax_t)nl_int_120_0 == (uintmax_t)nl_int_120_1);
    if (!(nl_binary_120)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint64_t nl_loan_result_123;
    {
        const nl_type_13 *const nl_local_31 = &nl_local_1;
        (void)nl_local_31;
        const uint64_t nl_actual_125_0 = ((uint64_t)UINTMAX_C(1));
        const nl_type_13 *const nl_actual_128_0 = nl_local_31;
        const nl_read_span_type_6 nl_span_128 = { nl_actual_128_0->elements, 40 };
        (void)nl_span_128;
        const nl_read_span_type_6 nl_actual_131_0 = nl_span_128;
        const size_t nl_actual_131_1 = ((size_t)UINTMAX_C(5));
        const size_t nl_actual_131_2 = ((size_t)UINTMAX_C(1));
        const nl_read_span_type_6 nl_span_131 = { nl_actual_131_2 ? nl_actual_131_0.data + nl_actual_131_1 : NULL, nl_actual_131_2 };
        (void)nl_span_131;
        nl_type_12 nl_result_132 = {.tag = 2, .some = nl_span_131};
        const nl_type_12 nl_actual_125_1 = nl_result_132;
        const uint64_t nl_call_125 = nl_fn_10(nl_actual_125_0, nl_actual_125_1);
        nl_loan_result_123 = nl_call_125;
    }
    const uint64_t nl_local_36 = nl_loan_result_123;
    (void)nl_local_36;
    const uint64_t nl_int_137_0 = nl_local_36;
    const uint64_t nl_int_137_1 = ((uint64_t)UINTMAX_C(2555943));
    const _Bool nl_binary_137 = (_Bool)((uintmax_t)nl_int_137_0 == (uintmax_t)nl_int_137_1);
    if (!(nl_binary_137)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint64_t nl_loan_result_140;
    {
        const nl_type_13 *const nl_local_37 = &nl_local_1;
        (void)nl_local_37;
        const uint64_t nl_actual_142_0 = ((uint64_t)UINTMAX_C(300286872));
        const nl_type_13 *const nl_actual_145_0 = nl_local_37;
        const nl_read_span_type_6 nl_span_145 = { nl_actual_145_0->elements, 40 };
        (void)nl_span_145;
        const nl_read_span_type_6 nl_actual_148_0 = nl_span_145;
        const size_t nl_actual_148_1 = ((size_t)UINTMAX_C(2));
        const size_t nl_actual_148_2 = ((size_t)UINTMAX_C(5));
        const nl_read_span_type_6 nl_span_148 = { nl_actual_148_2 ? nl_actual_148_0.data + nl_actual_148_1 : NULL, nl_actual_148_2 };
        (void)nl_span_148;
        nl_type_12 nl_result_149 = {.tag = 2, .some = nl_span_148};
        const nl_type_12 nl_actual_142_1 = nl_result_149;
        const uint64_t nl_call_142 = nl_fn_10(nl_actual_142_0, nl_actual_142_1);
        nl_loan_result_140 = nl_call_142;
    }
    const uint64_t nl_local_42 = nl_loan_result_140;
    (void)nl_local_42;
    const uint64_t nl_int_154_0 = nl_local_42;
    const uint64_t nl_int_154_1 = ((uint64_t)UINTMAX_C(627639347));
    const _Bool nl_binary_154 = (_Bool)((uintmax_t)nl_int_154_0 == (uintmax_t)nl_int_154_1);
    if (!(nl_binary_154)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint64_t nl_loan_result_157;
    {
        const nl_type_13 *const nl_local_43 = &nl_local_1;
        (void)nl_local_43;
        const uint64_t nl_actual_159_0 = ((uint64_t)UINTMAX_C(300286872));
        const nl_type_13 *const nl_actual_162_0 = nl_local_43;
        const nl_read_span_type_6 nl_span_162 = { nl_actual_162_0->elements, 40 };
        (void)nl_span_162;
        const nl_read_span_type_6 nl_actual_165_0 = nl_span_162;
        const size_t nl_actual_165_1 = ((size_t)UINTMAX_C(0));
        const size_t nl_actual_165_2 = ((size_t)UINTMAX_C(0));
        const nl_read_span_type_6 nl_span_165 = { nl_actual_165_2 ? nl_actual_165_0.data + nl_actual_165_1 : NULL, nl_actual_165_2 };
        (void)nl_span_165;
        nl_type_12 nl_result_166 = {.tag = 2, .some = nl_span_165};
        const nl_type_12 nl_actual_159_1 = nl_result_166;
        const uint64_t nl_call_159 = nl_fn_10(nl_actual_159_0, nl_actual_159_1);
        nl_loan_result_157 = nl_call_159;
    }
    const uint64_t nl_local_48 = nl_loan_result_157;
    (void)nl_local_48;
    const uint64_t nl_int_171_0 = nl_local_48;
    const uint64_t nl_int_171_1 = ((uint64_t)UINTMAX_C(300286872));
    const _Bool nl_binary_171 = (_Bool)((uintmax_t)nl_int_171_0 == (uintmax_t)nl_int_171_1);
    if (!(nl_binary_171)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint64_t nl_loan_result_174;
    {
        const nl_type_13 *const nl_local_49 = &nl_local_1;
        (void)nl_local_49;
        const uint64_t nl_actual_176_0 = ((uint64_t)UINTMAX_C(300286872));
        const nl_type_13 *const nl_actual_179_0 = nl_local_49;
        const nl_read_span_type_6 nl_span_179 = { nl_actual_179_0->elements, 40 };
        (void)nl_span_179;
        const nl_read_span_type_6 nl_actual_182_0 = nl_span_179;
        const size_t nl_actual_182_1 = ((size_t)UINTMAX_C(40));
        const size_t nl_actual_182_2 = ((size_t)UINTMAX_C(0));
        const nl_read_span_type_6 nl_span_182 = { nl_actual_182_2 ? nl_actual_182_0.data + nl_actual_182_1 : NULL, nl_actual_182_2 };
        (void)nl_span_182;
        nl_type_12 nl_result_183 = {.tag = 2, .some = nl_span_182};
        const nl_type_12 nl_actual_176_1 = nl_result_183;
        const uint64_t nl_call_176 = nl_fn_10(nl_actual_176_0, nl_actual_176_1);
        nl_loan_result_174 = nl_call_176;
    }
    const uint64_t nl_local_54 = nl_loan_result_174;
    (void)nl_local_54;
    const uint64_t nl_int_188_0 = nl_local_54;
    const uint64_t nl_int_188_1 = ((uint64_t)UINTMAX_C(300286872));
    const _Bool nl_binary_188 = (_Bool)((uintmax_t)nl_int_188_0 == (uintmax_t)nl_int_188_1);
    if (!(nl_binary_188)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint64_t nl_loan_result_191;
    {
        const nl_type_13 *const nl_local_55 = &nl_local_1;
        (void)nl_local_55;
        const uint64_t nl_actual_193_0 = ((uint64_t)UINTMAX_C(4294967295));
        const nl_type_13 *const nl_actual_196_0 = nl_local_55;
        const nl_read_span_type_6 nl_span_196 = { nl_actual_196_0->elements, 40 };
        (void)nl_span_196;
        const nl_read_span_type_6 nl_actual_199_0 = nl_span_196;
        const size_t nl_actual_199_1 = ((size_t)UINTMAX_C(0));
        const size_t nl_actual_199_2 = ((size_t)UINTMAX_C(0));
        const nl_read_span_type_6 nl_span_199 = { nl_actual_199_2 ? nl_actual_199_0.data + nl_actual_199_1 : NULL, nl_actual_199_2 };
        (void)nl_span_199;
        nl_type_12 nl_result_200 = {.tag = 2, .some = nl_span_199};
        const nl_type_12 nl_actual_193_1 = nl_result_200;
        const uint64_t nl_call_193 = nl_fn_10(nl_actual_193_0, nl_actual_193_1);
        nl_loan_result_191 = nl_call_193;
    }
    const uint64_t nl_local_60 = nl_loan_result_191;
    (void)nl_local_60;
    const uint64_t nl_int_205_0 = nl_local_60;
    const uint64_t nl_int_205_1 = ((uint64_t)UINTMAX_C(917518));
    const _Bool nl_binary_205 = (_Bool)((uintmax_t)nl_int_205_0 == (uintmax_t)nl_int_205_1);
    if (!(nl_binary_205)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

static int pank_self_test(void)
{
    nl_fn_16();
    return 0;
}

/* hand-written boundary: C pointer and length -> Option<span<read,u8>> */
static nl_type_12 pank_opt(const unsigned char *p, size_t n){ nl_type_12 o; memset(&o,0,sizeof o); if (p) { o.tag = 2; o.some.data = p; o.some.length = n; } else o.tag = 1; return o; }
unsigned long adler32_z(unsigned long a, const unsigned char *p, size_t n){ return (unsigned long)nl_fn_11((uint64_t)a, pank_opt(p,n)); }
unsigned long adler32(unsigned long a, const unsigned char *p, unsigned n){ return (unsigned long)nl_fn_10((uint64_t)a, pank_opt(p,n)); }
int pank_check(void){ return pank_self_test(); }
