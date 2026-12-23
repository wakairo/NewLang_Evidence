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
typedef struct { uint8_t f0; uint8_t f1; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 2 && _Alignof(nl_type_11) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 1, "NewLang nominal field layout");
typedef struct { uint8_t f0; uint8_t f1; uint8_t f2; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 3 && _Alignof(nl_type_12) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 1, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f2) == 2, "NewLang nominal field layout");
typedef struct { uint8_t elements[3]; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 3 && _Alignof(nl_type_10) == 1, "NewLang Array target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_10;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_10;
static nl_type_12 nl_fn_10(nl_type_10 *const nl_local_5, nl_type_10 *const nl_local_6, const uint8_t nl_local_7, const size_t nl_local_8);
static void nl_fn_11(void);

static nl_type_12 nl_fn_10(nl_type_10 *const nl_local_5, nl_type_10 *const nl_local_6, const uint8_t nl_local_7, const size_t nl_local_8)
{
    (void)nl_local_5;
    (void)nl_local_6;
    (void)nl_local_7;
    (void)nl_local_8;
    nl_type_10 *const nl_actual_3_0 = nl_local_5;
    const nl_write_span_type_10 nl_span_3 = { nl_actual_3_0->elements, 3 };
    (void)nl_span_3;
    const nl_write_span_type_10 nl_local_9 = nl_span_3;
    (void)nl_local_9;
    nl_type_10 *const nl_actual_7_0 = nl_local_6;
    const nl_write_span_type_10 nl_span_7 = { nl_actual_7_0->elements, 3 };
    (void)nl_span_7;
    const nl_write_span_type_10 nl_local_10 = nl_span_7;
    (void)nl_local_10;
    uint8_t nl_local_11 = 1;
    (void)nl_local_11;
    uint8_t nl_local_12 = 0;
    (void)nl_local_12;
    uint8_t nl_local_13 = 3;
    (void)nl_local_13;
    size_t nl_loop_carry_20 = ((size_t)UINTMAX_C(0));
    for (;;) {
        const size_t nl_local_14 = nl_loop_carry_20;
        (void)nl_local_14;
        const _Bool nl_binary_4 = nl_local_14 < nl_local_8;
        if (nl_binary_4) {
            const _Bool nl_binary_4 = nl_local_14 < ((size_t)UINTMAX_C(2));
            if (nl_binary_4) {
                const uint8_t nl_local_15 = nl_local_13;
                (void)nl_local_15;
                const uint8_t nl_int_7_0 = nl_local_15;
                const uint8_t nl_int_7_1 = 255;
                const _Bool nl_binary_7 = (_Bool)((uintmax_t)nl_int_7_0 < (uintmax_t)nl_int_7_1);
                uint8_t nl_if_value_4_8;
                if (nl_binary_7) {
                    const uint8_t nl_int_4_0 = nl_local_15;
                    const uint8_t nl_int_4_1 = 1;
                    const uint8_t nl_binary_4 = (uint8_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                    nl_if_value_4_8 = nl_binary_4;
                } else {
                    nl_if_value_4_8 = 0;
                }
                const uint8_t nl_local_16 = nl_if_value_4_8;
                (void)nl_local_16;
                {
                    uint8_t *const nl_local_17 = &nl_local_12;
                    (void)nl_local_17;
                    const uint8_t nl_incoming_13 = nl_local_16;
                    *nl_local_17 = nl_incoming_13;
                }
                const nl_write_span_type_10 nl_actual_19_0 = nl_local_9;
                const size_t nl_actual_19_1 = ((size_t)UINTMAX_C(2));
                uint8_t *const nl_span_19 = nl_actual_19_0.data + nl_actual_19_1;
                (void)nl_span_19;
                const uint8_t nl_read_20 = *nl_span_19;
                const uint8_t nl_local_18 = nl_read_20;
                (void)nl_local_18;
                {
                    uint8_t *const nl_local_19 = &nl_local_13;
                    (void)nl_local_19;
                    const uint8_t nl_incoming_25 = nl_local_18;
                    *nl_local_19 = nl_incoming_25;
                }
            } else {
                const uint8_t nl_int_4_0 = nl_local_12;
                const uint8_t nl_int_4_1 = 7;
                const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
                if (nl_binary_4) {
                } else {
                    const uint8_t nl_local_15 = 0;
                    (void)nl_local_15;
                    {
                        uint8_t *const nl_local_16 = &nl_local_13;
                        (void)nl_local_16;
                        const uint8_t nl_incoming_7 = nl_local_15;
                        *nl_local_16 = nl_incoming_7;
                    }
                    const uint8_t nl_local_17 = nl_local_7;
                    (void)nl_local_17;
                    {
                        uint8_t *const nl_local_18 = &nl_local_11;
                        (void)nl_local_18;
                        const uint8_t nl_incoming_16 = nl_local_17;
                        *nl_local_18 = nl_incoming_16;
                    }
                }
                const uint8_t nl_int_9_0 = nl_local_7;
                const uint8_t nl_int_9_1 = 5;
                const _Bool nl_binary_9 = (_Bool)((uintmax_t)nl_int_9_0 < (uintmax_t)nl_int_9_1);
                if (nl_binary_9) {
                    const _Bool nl_binary_4 = nl_local_14 < ((size_t)UINTMAX_C(3));
                    if (nl_binary_4) {
                        const uint8_t nl_local_15 = 0;
                        (void)nl_local_15;
                        const nl_write_span_type_10 nl_actual_8_0 = nl_local_10;
                        const size_t nl_actual_8_1 = nl_local_14;
                        uint8_t *const nl_span_8 = nl_actual_8_0.data + nl_actual_8_1;
                        (void)nl_span_8;
                        const uint8_t nl_incoming_5 = nl_local_15;
                        *nl_span_8 = nl_incoming_5;
                    } else {
                    }
                } else {
                }
            }
            const size_t nl_int_9_0 = nl_local_14;
            const size_t nl_int_9_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_9 = (size_t)((uintmax_t)nl_int_9_0 + (uintmax_t)nl_int_9_1);
            const size_t nl_loop_next_10_0 = nl_binary_9;
            nl_loop_carry_20 = nl_loop_next_10_0;
            continue;
        } else {
            break;
        }
    }
    const uint8_t nl_member_24 = nl_local_11;
    const uint8_t nl_member_26 = nl_local_12;
    const uint8_t nl_member_28 = nl_local_13;
    const nl_type_12 nl_product_22 = { .f0 = nl_member_24, .f1 = nl_member_26, .f2 = nl_member_28, };
    return nl_product_22;
}

static void nl_fn_11(void)
{
    const uint8_t nl_element_3 = 1;
    const uint8_t nl_element_4 = 2;
    const uint8_t nl_element_5 = 3;
    const nl_type_10 nl_array_2 = { .elements = { nl_element_3, nl_element_4, nl_element_5, } };
    nl_type_10 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    const uint8_t nl_element_9 = 4;
    const uint8_t nl_element_10 = 5;
    const uint8_t nl_element_11 = 6;
    const nl_type_10 nl_array_8 = { .elements = { nl_element_9, nl_element_10, nl_element_11, } };
    nl_type_10 nl_local_2 = nl_array_8;
    (void)nl_local_2;
    nl_type_12 nl_loan_result_14;
    {
        nl_type_10 *const nl_local_3 = &nl_local_1;
        (void)nl_local_3;
        nl_type_12 nl_loan_result_16;
        {
            nl_type_10 *const nl_local_4 = &nl_local_2;
            (void)nl_local_4;
            nl_type_10 *const nl_actual_18_0 = nl_local_3;
            nl_type_10 *const nl_actual_18_1 = nl_local_4;
            const uint8_t nl_actual_18_2 = 0;
            const size_t nl_actual_18_3 = ((size_t)UINTMAX_C(3));
            const nl_type_12 nl_call_18 = nl_fn_10(nl_actual_18_0, nl_actual_18_1, nl_actual_18_2, nl_actual_18_3);
            nl_loan_result_16 = nl_call_18;
        }
        nl_loan_result_14 = nl_loan_result_16;
    }
    const nl_type_12 nl_local_14 = nl_loan_result_14;
    (void)nl_local_14;
    uint8_t nl_loan_result_25;
    {
        const nl_type_10 *const nl_local_15 = &nl_local_1;
        (void)nl_local_15;
        const nl_type_10 *const nl_actual_28_0 = nl_local_15;
        const nl_read_span_type_10 nl_span_28 = { nl_actual_28_0->elements, 3 };
        (void)nl_span_28;
        const nl_read_span_type_10 nl_actual_30_0 = nl_span_28;
        const size_t nl_actual_30_1 = ((size_t)UINTMAX_C(0));
        const uint8_t *const nl_span_30 = nl_actual_30_0.data + nl_actual_30_1;
        (void)nl_span_30;
        const uint8_t nl_read_31 = *nl_span_30;
        nl_loan_result_25 = nl_read_31;
    }
    const uint8_t nl_local_16 = nl_loan_result_25;
    (void)nl_local_16;
    const uint8_t nl_int_36_0 = nl_local_16;
    const uint8_t nl_int_36_1 = 1;
    const _Bool nl_binary_36 = (_Bool)((uintmax_t)nl_int_36_0 == (uintmax_t)nl_int_36_1);
    if (!(nl_binary_36)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint8_t nl_loan_result_39;
    {
        const nl_type_10 *const nl_local_17 = &nl_local_2;
        (void)nl_local_17;
        const nl_type_10 *const nl_actual_42_0 = nl_local_17;
        const nl_read_span_type_10 nl_span_42 = { nl_actual_42_0->elements, 3 };
        (void)nl_span_42;
        const nl_read_span_type_10 nl_actual_44_0 = nl_span_42;
        const size_t nl_actual_44_1 = ((size_t)UINTMAX_C(0));
        const uint8_t *const nl_span_44 = nl_actual_44_0.data + nl_actual_44_1;
        (void)nl_span_44;
        const uint8_t nl_read_45 = *nl_span_44;
        nl_loan_result_39 = nl_read_45;
    }
    const uint8_t nl_local_18 = nl_loan_result_39;
    (void)nl_local_18;
    const uint8_t nl_int_50_0 = nl_local_18;
    const uint8_t nl_int_50_1 = 4;
    const _Bool nl_binary_50 = (_Bool)((uintmax_t)nl_int_50_0 == (uintmax_t)nl_int_50_1);
    if (!(nl_binary_50)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint8_t nl_loan_result_53;
    {
        const nl_type_10 *const nl_local_19 = &nl_local_1;
        (void)nl_local_19;
        const nl_type_10 *const nl_actual_56_0 = nl_local_19;
        const nl_read_span_type_10 nl_span_56 = { nl_actual_56_0->elements, 3 };
        (void)nl_span_56;
        const nl_read_span_type_10 nl_actual_58_0 = nl_span_56;
        const size_t nl_actual_58_1 = ((size_t)UINTMAX_C(1));
        const uint8_t *const nl_span_58 = nl_actual_58_0.data + nl_actual_58_1;
        (void)nl_span_58;
        const uint8_t nl_read_59 = *nl_span_58;
        nl_loan_result_53 = nl_read_59;
    }
    const uint8_t nl_local_20 = nl_loan_result_53;
    (void)nl_local_20;
    const uint8_t nl_int_64_0 = nl_local_20;
    const uint8_t nl_int_64_1 = 2;
    const _Bool nl_binary_64 = (_Bool)((uintmax_t)nl_int_64_0 == (uintmax_t)nl_int_64_1);
    if (!(nl_binary_64)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint8_t nl_loan_result_67;
    {
        const nl_type_10 *const nl_local_21 = &nl_local_2;
        (void)nl_local_21;
        const nl_type_10 *const nl_actual_70_0 = nl_local_21;
        const nl_read_span_type_10 nl_span_70 = { nl_actual_70_0->elements, 3 };
        (void)nl_span_70;
        const nl_read_span_type_10 nl_actual_72_0 = nl_span_70;
        const size_t nl_actual_72_1 = ((size_t)UINTMAX_C(1));
        const uint8_t *const nl_span_72 = nl_actual_72_0.data + nl_actual_72_1;
        (void)nl_span_72;
        const uint8_t nl_read_73 = *nl_span_72;
        nl_loan_result_67 = nl_read_73;
    }
    const uint8_t nl_local_22 = nl_loan_result_67;
    (void)nl_local_22;
    const uint8_t nl_int_78_0 = nl_local_22;
    const uint8_t nl_int_78_1 = 5;
    const _Bool nl_binary_78 = (_Bool)((uintmax_t)nl_int_78_0 == (uintmax_t)nl_int_78_1);
    if (!(nl_binary_78)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint8_t nl_loan_result_81;
    {
        const nl_type_10 *const nl_local_23 = &nl_local_1;
        (void)nl_local_23;
        const nl_type_10 *const nl_actual_84_0 = nl_local_23;
        const nl_read_span_type_10 nl_span_84 = { nl_actual_84_0->elements, 3 };
        (void)nl_span_84;
        const nl_read_span_type_10 nl_actual_86_0 = nl_span_84;
        const size_t nl_actual_86_1 = ((size_t)UINTMAX_C(2));
        const uint8_t *const nl_span_86 = nl_actual_86_0.data + nl_actual_86_1;
        (void)nl_span_86;
        const uint8_t nl_read_87 = *nl_span_86;
        nl_loan_result_81 = nl_read_87;
    }
    const uint8_t nl_local_24 = nl_loan_result_81;
    (void)nl_local_24;
    const uint8_t nl_int_92_0 = nl_local_24;
    const uint8_t nl_int_92_1 = 3;
    const _Bool nl_binary_92 = (_Bool)((uintmax_t)nl_int_92_0 == (uintmax_t)nl_int_92_1);
    if (!(nl_binary_92)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint8_t nl_loan_result_95;
    {
        const nl_type_10 *const nl_local_25 = &nl_local_2;
        (void)nl_local_25;
        const nl_type_10 *const nl_actual_98_0 = nl_local_25;
        const nl_read_span_type_10 nl_span_98 = { nl_actual_98_0->elements, 3 };
        (void)nl_span_98;
        const nl_read_span_type_10 nl_actual_100_0 = nl_span_98;
        const size_t nl_actual_100_1 = ((size_t)UINTMAX_C(2));
        const uint8_t *const nl_span_100 = nl_actual_100_0.data + nl_actual_100_1;
        (void)nl_span_100;
        const uint8_t nl_read_101 = *nl_span_100;
        nl_loan_result_95 = nl_read_101;
    }
    const uint8_t nl_local_26 = nl_loan_result_95;
    (void)nl_local_26;
    const uint8_t nl_int_106_0 = nl_local_26;
    const uint8_t nl_int_106_1 = 0;
    const _Bool nl_binary_106 = (_Bool)((uintmax_t)nl_int_106_0 == (uintmax_t)nl_int_106_1);
    if (!(nl_binary_106)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_local_27 = nl_local_14.f0;
    (void)nl_local_27;
    const uint8_t nl_int_114_0 = nl_local_27;
    const uint8_t nl_int_114_1 = 0;
    const _Bool nl_binary_114 = (_Bool)((uintmax_t)nl_int_114_0 == (uintmax_t)nl_int_114_1);
    if (!(nl_binary_114)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_local_28 = nl_local_14.f1;
    (void)nl_local_28;
    const uint8_t nl_int_122_0 = nl_local_28;
    const uint8_t nl_int_122_1 = 4;
    const _Bool nl_binary_122 = (_Bool)((uintmax_t)nl_int_122_0 == (uintmax_t)nl_int_122_1);
    if (!(nl_binary_122)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_local_29 = nl_local_14.f2;
    (void)nl_local_29;
    const uint8_t nl_int_130_0 = nl_local_29;
    const uint8_t nl_int_130_1 = 0;
    const _Bool nl_binary_130 = (_Bool)((uintmax_t)nl_int_130_0 == (uintmax_t)nl_int_130_1);
    if (!(nl_binary_130)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_element_134 = 1;
    const uint8_t nl_element_135 = 2;
    const uint8_t nl_element_136 = 3;
    const nl_type_10 nl_array_133 = { .elements = { nl_element_134, nl_element_135, nl_element_136, } };
    nl_type_10 nl_local_30 = nl_array_133;
    (void)nl_local_30;
    const uint8_t nl_element_140 = 4;
    const uint8_t nl_element_141 = 5;
    const uint8_t nl_element_142 = 6;
    const nl_type_10 nl_array_139 = { .elements = { nl_element_140, nl_element_141, nl_element_142, } };
    nl_type_10 nl_local_31 = nl_array_139;
    (void)nl_local_31;
    nl_type_12 nl_loan_result_145;
    {
        nl_type_10 *const nl_local_32 = &nl_local_30;
        (void)nl_local_32;
        nl_type_12 nl_loan_result_147;
        {
            nl_type_10 *const nl_local_33 = &nl_local_31;
            (void)nl_local_33;
            nl_type_10 *const nl_actual_149_0 = nl_local_32;
            nl_type_10 *const nl_actual_149_1 = nl_local_33;
            const uint8_t nl_actual_149_2 = 1;
            const size_t nl_actual_149_3 = ((size_t)UINTMAX_C(4));
            const nl_type_12 nl_call_149 = nl_fn_10(nl_actual_149_0, nl_actual_149_1, nl_actual_149_2, nl_actual_149_3);
            nl_loan_result_147 = nl_call_149;
        }
        nl_loan_result_145 = nl_loan_result_147;
    }
    const nl_type_12 nl_local_43 = nl_loan_result_145;
    (void)nl_local_43;
    uint8_t nl_loan_result_156;
    {
        const nl_type_10 *const nl_local_44 = &nl_local_30;
        (void)nl_local_44;
        const nl_type_10 *const nl_actual_159_0 = nl_local_44;
        const nl_read_span_type_10 nl_span_159 = { nl_actual_159_0->elements, 3 };
        (void)nl_span_159;
        const nl_read_span_type_10 nl_actual_161_0 = nl_span_159;
        const size_t nl_actual_161_1 = ((size_t)UINTMAX_C(0));
        const uint8_t *const nl_span_161 = nl_actual_161_0.data + nl_actual_161_1;
        (void)nl_span_161;
        const uint8_t nl_read_162 = *nl_span_161;
        nl_loan_result_156 = nl_read_162;
    }
    const uint8_t nl_local_45 = nl_loan_result_156;
    (void)nl_local_45;
    const uint8_t nl_int_167_0 = nl_local_45;
    const uint8_t nl_int_167_1 = 1;
    const _Bool nl_binary_167 = (_Bool)((uintmax_t)nl_int_167_0 == (uintmax_t)nl_int_167_1);
    if (!(nl_binary_167)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint8_t nl_loan_result_170;
    {
        const nl_type_10 *const nl_local_46 = &nl_local_31;
        (void)nl_local_46;
        const nl_type_10 *const nl_actual_173_0 = nl_local_46;
        const nl_read_span_type_10 nl_span_173 = { nl_actual_173_0->elements, 3 };
        (void)nl_span_173;
        const nl_read_span_type_10 nl_actual_175_0 = nl_span_173;
        const size_t nl_actual_175_1 = ((size_t)UINTMAX_C(0));
        const uint8_t *const nl_span_175 = nl_actual_175_0.data + nl_actual_175_1;
        (void)nl_span_175;
        const uint8_t nl_read_176 = *nl_span_175;
        nl_loan_result_170 = nl_read_176;
    }
    const uint8_t nl_local_47 = nl_loan_result_170;
    (void)nl_local_47;
    const uint8_t nl_int_181_0 = nl_local_47;
    const uint8_t nl_int_181_1 = 4;
    const _Bool nl_binary_181 = (_Bool)((uintmax_t)nl_int_181_0 == (uintmax_t)nl_int_181_1);
    if (!(nl_binary_181)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint8_t nl_loan_result_184;
    {
        const nl_type_10 *const nl_local_48 = &nl_local_30;
        (void)nl_local_48;
        const nl_type_10 *const nl_actual_187_0 = nl_local_48;
        const nl_read_span_type_10 nl_span_187 = { nl_actual_187_0->elements, 3 };
        (void)nl_span_187;
        const nl_read_span_type_10 nl_actual_189_0 = nl_span_187;
        const size_t nl_actual_189_1 = ((size_t)UINTMAX_C(1));
        const uint8_t *const nl_span_189 = nl_actual_189_0.data + nl_actual_189_1;
        (void)nl_span_189;
        const uint8_t nl_read_190 = *nl_span_189;
        nl_loan_result_184 = nl_read_190;
    }
    const uint8_t nl_local_49 = nl_loan_result_184;
    (void)nl_local_49;
    const uint8_t nl_int_195_0 = nl_local_49;
    const uint8_t nl_int_195_1 = 2;
    const _Bool nl_binary_195 = (_Bool)((uintmax_t)nl_int_195_0 == (uintmax_t)nl_int_195_1);
    if (!(nl_binary_195)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint8_t nl_loan_result_198;
    {
        const nl_type_10 *const nl_local_50 = &nl_local_31;
        (void)nl_local_50;
        const nl_type_10 *const nl_actual_201_0 = nl_local_50;
        const nl_read_span_type_10 nl_span_201 = { nl_actual_201_0->elements, 3 };
        (void)nl_span_201;
        const nl_read_span_type_10 nl_actual_203_0 = nl_span_201;
        const size_t nl_actual_203_1 = ((size_t)UINTMAX_C(1));
        const uint8_t *const nl_span_203 = nl_actual_203_0.data + nl_actual_203_1;
        (void)nl_span_203;
        const uint8_t nl_read_204 = *nl_span_203;
        nl_loan_result_198 = nl_read_204;
    }
    const uint8_t nl_local_51 = nl_loan_result_198;
    (void)nl_local_51;
    const uint8_t nl_int_209_0 = nl_local_51;
    const uint8_t nl_int_209_1 = 5;
    const _Bool nl_binary_209 = (_Bool)((uintmax_t)nl_int_209_0 == (uintmax_t)nl_int_209_1);
    if (!(nl_binary_209)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint8_t nl_loan_result_212;
    {
        const nl_type_10 *const nl_local_52 = &nl_local_30;
        (void)nl_local_52;
        const nl_type_10 *const nl_actual_215_0 = nl_local_52;
        const nl_read_span_type_10 nl_span_215 = { nl_actual_215_0->elements, 3 };
        (void)nl_span_215;
        const nl_read_span_type_10 nl_actual_217_0 = nl_span_215;
        const size_t nl_actual_217_1 = ((size_t)UINTMAX_C(2));
        const uint8_t *const nl_span_217 = nl_actual_217_0.data + nl_actual_217_1;
        (void)nl_span_217;
        const uint8_t nl_read_218 = *nl_span_217;
        nl_loan_result_212 = nl_read_218;
    }
    const uint8_t nl_local_53 = nl_loan_result_212;
    (void)nl_local_53;
    const uint8_t nl_int_223_0 = nl_local_53;
    const uint8_t nl_int_223_1 = 3;
    const _Bool nl_binary_223 = (_Bool)((uintmax_t)nl_int_223_0 == (uintmax_t)nl_int_223_1);
    if (!(nl_binary_223)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint8_t nl_loan_result_226;
    {
        const nl_type_10 *const nl_local_54 = &nl_local_31;
        (void)nl_local_54;
        const nl_type_10 *const nl_actual_229_0 = nl_local_54;
        const nl_read_span_type_10 nl_span_229 = { nl_actual_229_0->elements, 3 };
        (void)nl_span_229;
        const nl_read_span_type_10 nl_actual_231_0 = nl_span_229;
        const size_t nl_actual_231_1 = ((size_t)UINTMAX_C(2));
        const uint8_t *const nl_span_231 = nl_actual_231_0.data + nl_actual_231_1;
        (void)nl_span_231;
        const uint8_t nl_read_232 = *nl_span_231;
        nl_loan_result_226 = nl_read_232;
    }
    const uint8_t nl_local_55 = nl_loan_result_226;
    (void)nl_local_55;
    const uint8_t nl_int_237_0 = nl_local_55;
    const uint8_t nl_int_237_1 = 0;
    const _Bool nl_binary_237 = (_Bool)((uintmax_t)nl_int_237_0 == (uintmax_t)nl_int_237_1);
    if (!(nl_binary_237)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_local_56 = nl_local_43.f0;
    (void)nl_local_56;
    const uint8_t nl_int_245_0 = nl_local_56;
    const uint8_t nl_int_245_1 = 1;
    const _Bool nl_binary_245 = (_Bool)((uintmax_t)nl_int_245_0 == (uintmax_t)nl_int_245_1);
    if (!(nl_binary_245)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_local_57 = nl_local_43.f1;
    (void)nl_local_57;
    const uint8_t nl_int_253_0 = nl_local_57;
    const uint8_t nl_int_253_1 = 4;
    const _Bool nl_binary_253 = (_Bool)((uintmax_t)nl_int_253_0 == (uintmax_t)nl_int_253_1);
    if (!(nl_binary_253)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_local_58 = nl_local_43.f2;
    (void)nl_local_58;
    const uint8_t nl_int_261_0 = nl_local_58;
    const uint8_t nl_int_261_1 = 0;
    const _Bool nl_binary_261 = (_Bool)((uintmax_t)nl_int_261_0 == (uintmax_t)nl_int_261_1);
    if (!(nl_binary_261)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_element_265 = 1;
    const uint8_t nl_element_266 = 2;
    const uint8_t nl_element_267 = 3;
    const nl_type_10 nl_array_264 = { .elements = { nl_element_265, nl_element_266, nl_element_267, } };
    nl_type_10 nl_local_59 = nl_array_264;
    (void)nl_local_59;
    const uint8_t nl_element_271 = 4;
    const uint8_t nl_element_272 = 5;
    const uint8_t nl_element_273 = 6;
    const nl_type_10 nl_array_270 = { .elements = { nl_element_271, nl_element_272, nl_element_273, } };
    nl_type_10 nl_local_60 = nl_array_270;
    (void)nl_local_60;
    nl_type_12 nl_loan_result_276;
    {
        nl_type_10 *const nl_local_61 = &nl_local_59;
        (void)nl_local_61;
        nl_type_12 nl_loan_result_278;
        {
            nl_type_10 *const nl_local_62 = &nl_local_60;
            (void)nl_local_62;
            nl_type_10 *const nl_actual_280_0 = nl_local_61;
            nl_type_10 *const nl_actual_280_1 = nl_local_62;
            const uint8_t nl_actual_280_2 = 255;
            const size_t nl_actual_280_3 = ((size_t)UINTMAX_C(0));
            const nl_type_12 nl_call_280 = nl_fn_10(nl_actual_280_0, nl_actual_280_1, nl_actual_280_2, nl_actual_280_3);
            nl_loan_result_278 = nl_call_280;
        }
        nl_loan_result_276 = nl_loan_result_278;
    }
    const nl_type_12 nl_local_72 = nl_loan_result_276;
    (void)nl_local_72;
    uint8_t nl_loan_result_287;
    {
        const nl_type_10 *const nl_local_73 = &nl_local_59;
        (void)nl_local_73;
        const nl_type_10 *const nl_actual_290_0 = nl_local_73;
        const nl_read_span_type_10 nl_span_290 = { nl_actual_290_0->elements, 3 };
        (void)nl_span_290;
        const nl_read_span_type_10 nl_actual_292_0 = nl_span_290;
        const size_t nl_actual_292_1 = ((size_t)UINTMAX_C(0));
        const uint8_t *const nl_span_292 = nl_actual_292_0.data + nl_actual_292_1;
        (void)nl_span_292;
        const uint8_t nl_read_293 = *nl_span_292;
        nl_loan_result_287 = nl_read_293;
    }
    const uint8_t nl_local_74 = nl_loan_result_287;
    (void)nl_local_74;
    const uint8_t nl_int_298_0 = nl_local_74;
    const uint8_t nl_int_298_1 = 1;
    const _Bool nl_binary_298 = (_Bool)((uintmax_t)nl_int_298_0 == (uintmax_t)nl_int_298_1);
    if (!(nl_binary_298)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint8_t nl_loan_result_301;
    {
        const nl_type_10 *const nl_local_75 = &nl_local_60;
        (void)nl_local_75;
        const nl_type_10 *const nl_actual_304_0 = nl_local_75;
        const nl_read_span_type_10 nl_span_304 = { nl_actual_304_0->elements, 3 };
        (void)nl_span_304;
        const nl_read_span_type_10 nl_actual_306_0 = nl_span_304;
        const size_t nl_actual_306_1 = ((size_t)UINTMAX_C(0));
        const uint8_t *const nl_span_306 = nl_actual_306_0.data + nl_actual_306_1;
        (void)nl_span_306;
        const uint8_t nl_read_307 = *nl_span_306;
        nl_loan_result_301 = nl_read_307;
    }
    const uint8_t nl_local_76 = nl_loan_result_301;
    (void)nl_local_76;
    const uint8_t nl_int_312_0 = nl_local_76;
    const uint8_t nl_int_312_1 = 4;
    const _Bool nl_binary_312 = (_Bool)((uintmax_t)nl_int_312_0 == (uintmax_t)nl_int_312_1);
    if (!(nl_binary_312)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint8_t nl_loan_result_315;
    {
        const nl_type_10 *const nl_local_77 = &nl_local_59;
        (void)nl_local_77;
        const nl_type_10 *const nl_actual_318_0 = nl_local_77;
        const nl_read_span_type_10 nl_span_318 = { nl_actual_318_0->elements, 3 };
        (void)nl_span_318;
        const nl_read_span_type_10 nl_actual_320_0 = nl_span_318;
        const size_t nl_actual_320_1 = ((size_t)UINTMAX_C(1));
        const uint8_t *const nl_span_320 = nl_actual_320_0.data + nl_actual_320_1;
        (void)nl_span_320;
        const uint8_t nl_read_321 = *nl_span_320;
        nl_loan_result_315 = nl_read_321;
    }
    const uint8_t nl_local_78 = nl_loan_result_315;
    (void)nl_local_78;
    const uint8_t nl_int_326_0 = nl_local_78;
    const uint8_t nl_int_326_1 = 2;
    const _Bool nl_binary_326 = (_Bool)((uintmax_t)nl_int_326_0 == (uintmax_t)nl_int_326_1);
    if (!(nl_binary_326)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint8_t nl_loan_result_329;
    {
        const nl_type_10 *const nl_local_79 = &nl_local_60;
        (void)nl_local_79;
        const nl_type_10 *const nl_actual_332_0 = nl_local_79;
        const nl_read_span_type_10 nl_span_332 = { nl_actual_332_0->elements, 3 };
        (void)nl_span_332;
        const nl_read_span_type_10 nl_actual_334_0 = nl_span_332;
        const size_t nl_actual_334_1 = ((size_t)UINTMAX_C(1));
        const uint8_t *const nl_span_334 = nl_actual_334_0.data + nl_actual_334_1;
        (void)nl_span_334;
        const uint8_t nl_read_335 = *nl_span_334;
        nl_loan_result_329 = nl_read_335;
    }
    const uint8_t nl_local_80 = nl_loan_result_329;
    (void)nl_local_80;
    const uint8_t nl_int_340_0 = nl_local_80;
    const uint8_t nl_int_340_1 = 5;
    const _Bool nl_binary_340 = (_Bool)((uintmax_t)nl_int_340_0 == (uintmax_t)nl_int_340_1);
    if (!(nl_binary_340)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint8_t nl_loan_result_343;
    {
        const nl_type_10 *const nl_local_81 = &nl_local_59;
        (void)nl_local_81;
        const nl_type_10 *const nl_actual_346_0 = nl_local_81;
        const nl_read_span_type_10 nl_span_346 = { nl_actual_346_0->elements, 3 };
        (void)nl_span_346;
        const nl_read_span_type_10 nl_actual_348_0 = nl_span_346;
        const size_t nl_actual_348_1 = ((size_t)UINTMAX_C(2));
        const uint8_t *const nl_span_348 = nl_actual_348_0.data + nl_actual_348_1;
        (void)nl_span_348;
        const uint8_t nl_read_349 = *nl_span_348;
        nl_loan_result_343 = nl_read_349;
    }
    const uint8_t nl_local_82 = nl_loan_result_343;
    (void)nl_local_82;
    const uint8_t nl_int_354_0 = nl_local_82;
    const uint8_t nl_int_354_1 = 3;
    const _Bool nl_binary_354 = (_Bool)((uintmax_t)nl_int_354_0 == (uintmax_t)nl_int_354_1);
    if (!(nl_binary_354)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint8_t nl_loan_result_357;
    {
        const nl_type_10 *const nl_local_83 = &nl_local_60;
        (void)nl_local_83;
        const nl_type_10 *const nl_actual_360_0 = nl_local_83;
        const nl_read_span_type_10 nl_span_360 = { nl_actual_360_0->elements, 3 };
        (void)nl_span_360;
        const nl_read_span_type_10 nl_actual_362_0 = nl_span_360;
        const size_t nl_actual_362_1 = ((size_t)UINTMAX_C(2));
        const uint8_t *const nl_span_362 = nl_actual_362_0.data + nl_actual_362_1;
        (void)nl_span_362;
        const uint8_t nl_read_363 = *nl_span_362;
        nl_loan_result_357 = nl_read_363;
    }
    const uint8_t nl_local_84 = nl_loan_result_357;
    (void)nl_local_84;
    const uint8_t nl_int_368_0 = nl_local_84;
    const uint8_t nl_int_368_1 = 6;
    const _Bool nl_binary_368 = (_Bool)((uintmax_t)nl_int_368_0 == (uintmax_t)nl_int_368_1);
    if (!(nl_binary_368)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_local_85 = nl_local_72.f0;
    (void)nl_local_85;
    const uint8_t nl_int_376_0 = nl_local_85;
    const uint8_t nl_int_376_1 = 1;
    const _Bool nl_binary_376 = (_Bool)((uintmax_t)nl_int_376_0 == (uintmax_t)nl_int_376_1);
    if (!(nl_binary_376)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_local_86 = nl_local_72.f1;
    (void)nl_local_86;
    const uint8_t nl_int_384_0 = nl_local_86;
    const uint8_t nl_int_384_1 = 0;
    const _Bool nl_binary_384 = (_Bool)((uintmax_t)nl_int_384_0 == (uintmax_t)nl_int_384_1);
    if (!(nl_binary_384)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_local_87 = nl_local_72.f2;
    (void)nl_local_87;
    const uint8_t nl_int_392_0 = nl_local_87;
    const uint8_t nl_int_392_1 = 3;
    const _Bool nl_binary_392 = (_Bool)((uintmax_t)nl_int_392_0 == (uintmax_t)nl_int_392_1);
    if (!(nl_binary_392)) {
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
