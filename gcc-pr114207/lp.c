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
typedef struct { uint8_t elements[3]; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 3 && _Alignof(nl_type_10) == 1, "NewLang Array target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_10;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_10;
static uint8_t nl_fn_10(nl_type_10 *const nl_local_3, const size_t nl_local_4, const size_t nl_local_5, const uint8_t nl_local_6);
static void nl_fn_11(void);

static uint8_t nl_fn_10(nl_type_10 *const nl_local_3, const size_t nl_local_4, const size_t nl_local_5, const uint8_t nl_local_6)
{
    (void)nl_local_3;
    (void)nl_local_4;
    (void)nl_local_5;
    (void)nl_local_6;
    nl_type_10 *const nl_actual_3_0 = nl_local_3;
    const nl_write_span_type_10 nl_span_3 = { nl_actual_3_0->elements, 3 };
    (void)nl_span_3;
    const nl_write_span_type_10 nl_local_7 = nl_span_3;
    (void)nl_local_7;
    const _Bool nl_binary_8 = nl_local_4 == ((size_t)UINTMAX_C(2));
    if (nl_binary_8) {
        const nl_write_span_type_10 nl_actual_5_0 = nl_local_7;
        const size_t nl_actual_5_1 = nl_local_4;
        uint8_t *const nl_span_5 = nl_actual_5_0.data + nl_actual_5_1;
        (void)nl_span_5;
        const uint8_t nl_incoming_2 = 0;
        *nl_span_5 = nl_incoming_2;
    } else {
    }
    uint8_t nl_loop_value_13;
    size_t nl_loop_carry_13 = ((size_t)UINTMAX_C(0));
    uint8_t nl_loop_carry_13_1 = nl_local_6;
    for (;;) {
        const size_t nl_local_8 = nl_loop_carry_13;
        (void)nl_local_8;
        const uint8_t nl_local_9 = nl_loop_carry_13_1;
        (void)nl_local_9;
        const _Bool nl_binary_4 = nl_local_8 < nl_local_5;
        if (nl_binary_4) {
            const size_t nl_int_4_0 = nl_local_8;
            const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
            const size_t nl_loop_next_9_0 = nl_binary_4;
            const uint8_t nl_int_7_0 = nl_local_9;
            const uint8_t nl_int_7_1 = 100;
            const _Bool nl_binary_7 = (_Bool)((uintmax_t)nl_int_7_0 < (uintmax_t)nl_int_7_1);
            uint8_t nl_if_value_3_8;
            if (nl_binary_7) {
                nl_if_value_3_8 = 7;
            } else {
                const uint8_t nl_int_4_0 = nl_local_9;
                const uint8_t nl_int_4_1 = 200;
                const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 < (uintmax_t)nl_int_4_1);
                uint8_t nl_if_value_4_5;
                if (nl_binary_4) {
                    const uint8_t nl_int_4_0 = nl_local_9;
                    const uint8_t nl_int_4_1 = 3;
                    const uint8_t nl_binary_4 = (uint8_t)((uintmax_t)nl_int_4_0 / (uintmax_t)nl_int_4_1);
                    nl_if_value_4_5 = nl_binary_4;
                } else {
                    nl_if_value_4_5 = 90;
                }
                nl_if_value_3_8 = nl_if_value_4_5;
            }
            const uint8_t nl_loop_next_9_1 = nl_if_value_3_8;
            nl_loop_carry_13 = nl_loop_next_9_0;
            nl_loop_carry_13_1 = nl_loop_next_9_1;
            continue;
        } else {
            nl_loop_value_13 = nl_local_9;
            break;
        }
    }
    return nl_loop_value_13;
}

static void nl_fn_11(void)
{
    const uint8_t nl_element_3 = 4;
    const uint8_t nl_element_4 = 5;
    const uint8_t nl_element_5 = 6;
    const nl_type_10 nl_array_2 = { .elements = { nl_element_3, nl_element_4, nl_element_5, } };
    nl_type_10 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    uint8_t nl_loan_result_8;
    {
        nl_type_10 *const nl_local_2 = &nl_local_1;
        (void)nl_local_2;
        nl_type_10 *const nl_actual_10_0 = nl_local_2;
        const size_t nl_actual_10_1 = ((size_t)UINTMAX_C(2));
        const size_t nl_actual_10_2 = ((size_t)UINTMAX_C(5));
        const uint8_t nl_actual_10_3 = 3;
        const uint8_t nl_call_10 = nl_fn_10(nl_actual_10_0, nl_actual_10_1, nl_actual_10_2, nl_actual_10_3);
        nl_loan_result_8 = nl_call_10;
    }
    const uint8_t nl_local_8 = nl_loan_result_8;
    (void)nl_local_8;
    const uint8_t nl_int_19_0 = nl_local_8;
    const uint8_t nl_int_19_1 = 7;
    const _Bool nl_binary_19 = (_Bool)((uintmax_t)nl_int_19_0 == (uintmax_t)nl_int_19_1);
    if (!(nl_binary_19)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint8_t nl_loan_result_22;
    {
        const nl_type_10 *const nl_local_9 = &nl_local_1;
        (void)nl_local_9;
        const nl_type_10 *const nl_actual_25_0 = nl_local_9;
        const nl_read_span_type_10 nl_span_25 = { nl_actual_25_0->elements, 3 };
        (void)nl_span_25;
        const nl_read_span_type_10 nl_actual_27_0 = nl_span_25;
        const size_t nl_actual_27_1 = ((size_t)UINTMAX_C(2));
        const uint8_t *const nl_span_27 = nl_actual_27_0.data + nl_actual_27_1;
        (void)nl_span_27;
        const uint8_t nl_read_28 = *nl_span_27;
        nl_loan_result_22 = nl_read_28;
    }
    const uint8_t nl_local_10 = nl_loan_result_22;
    (void)nl_local_10;
    const uint8_t nl_int_33_0 = nl_local_10;
    const uint8_t nl_int_33_1 = 0;
    const _Bool nl_binary_33 = (_Bool)((uintmax_t)nl_int_33_0 == (uintmax_t)nl_int_33_1);
    if (!(nl_binary_33)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_element_37 = 4;
    const uint8_t nl_element_38 = 5;
    const uint8_t nl_element_39 = 6;
    const nl_type_10 nl_array_36 = { .elements = { nl_element_37, nl_element_38, nl_element_39, } };
    nl_type_10 nl_local_11 = nl_array_36;
    (void)nl_local_11;
    uint8_t nl_loan_result_42;
    {
        nl_type_10 *const nl_local_12 = &nl_local_11;
        (void)nl_local_12;
        nl_type_10 *const nl_actual_44_0 = nl_local_12;
        const size_t nl_actual_44_1 = ((size_t)UINTMAX_C(1));
        const size_t nl_actual_44_2 = ((size_t)UINTMAX_C(12));
        const uint8_t nl_actual_44_3 = 43;
        const uint8_t nl_call_44 = nl_fn_10(nl_actual_44_0, nl_actual_44_1, nl_actual_44_2, nl_actual_44_3);
        nl_loan_result_42 = nl_call_44;
    }
    const uint8_t nl_local_18 = nl_loan_result_42;
    (void)nl_local_18;
    const uint8_t nl_int_53_0 = nl_local_18;
    const uint8_t nl_int_53_1 = 7;
    const _Bool nl_binary_53 = (_Bool)((uintmax_t)nl_int_53_0 == (uintmax_t)nl_int_53_1);
    if (!(nl_binary_53)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint8_t nl_loan_result_56;
    {
        const nl_type_10 *const nl_local_19 = &nl_local_11;
        (void)nl_local_19;
        const nl_type_10 *const nl_actual_59_0 = nl_local_19;
        const nl_read_span_type_10 nl_span_59 = { nl_actual_59_0->elements, 3 };
        (void)nl_span_59;
        const nl_read_span_type_10 nl_actual_61_0 = nl_span_59;
        const size_t nl_actual_61_1 = ((size_t)UINTMAX_C(2));
        const uint8_t *const nl_span_61 = nl_actual_61_0.data + nl_actual_61_1;
        (void)nl_span_61;
        const uint8_t nl_read_62 = *nl_span_61;
        nl_loan_result_56 = nl_read_62;
    }
    const uint8_t nl_local_20 = nl_loan_result_56;
    (void)nl_local_20;
    const uint8_t nl_int_67_0 = nl_local_20;
    const uint8_t nl_int_67_1 = 6;
    const _Bool nl_binary_67 = (_Bool)((uintmax_t)nl_int_67_0 == (uintmax_t)nl_int_67_1);
    if (!(nl_binary_67)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_element_71 = 4;
    const uint8_t nl_element_72 = 5;
    const uint8_t nl_element_73 = 6;
    const nl_type_10 nl_array_70 = { .elements = { nl_element_71, nl_element_72, nl_element_73, } };
    nl_type_10 nl_local_21 = nl_array_70;
    (void)nl_local_21;
    uint8_t nl_loan_result_76;
    {
        nl_type_10 *const nl_local_22 = &nl_local_21;
        (void)nl_local_22;
        nl_type_10 *const nl_actual_78_0 = nl_local_22;
        const size_t nl_actual_78_1 = ((size_t)UINTMAX_C(2));
        const size_t nl_actual_78_2 = ((size_t)UINTMAX_C(19));
        const uint8_t nl_actual_78_3 = 83;
        const uint8_t nl_call_78 = nl_fn_10(nl_actual_78_0, nl_actual_78_1, nl_actual_78_2, nl_actual_78_3);
        nl_loan_result_76 = nl_call_78;
    }
    const uint8_t nl_local_28 = nl_loan_result_76;
    (void)nl_local_28;
    const uint8_t nl_int_87_0 = nl_local_28;
    const uint8_t nl_int_87_1 = 7;
    const _Bool nl_binary_87 = (_Bool)((uintmax_t)nl_int_87_0 == (uintmax_t)nl_int_87_1);
    if (!(nl_binary_87)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint8_t nl_loan_result_90;
    {
        const nl_type_10 *const nl_local_29 = &nl_local_21;
        (void)nl_local_29;
        const nl_type_10 *const nl_actual_93_0 = nl_local_29;
        const nl_read_span_type_10 nl_span_93 = { nl_actual_93_0->elements, 3 };
        (void)nl_span_93;
        const nl_read_span_type_10 nl_actual_95_0 = nl_span_93;
        const size_t nl_actual_95_1 = ((size_t)UINTMAX_C(2));
        const uint8_t *const nl_span_95 = nl_actual_95_0.data + nl_actual_95_1;
        (void)nl_span_95;
        const uint8_t nl_read_96 = *nl_span_95;
        nl_loan_result_90 = nl_read_96;
    }
    const uint8_t nl_local_30 = nl_loan_result_90;
    (void)nl_local_30;
    const uint8_t nl_int_101_0 = nl_local_30;
    const uint8_t nl_int_101_1 = 0;
    const _Bool nl_binary_101 = (_Bool)((uintmax_t)nl_int_101_0 == (uintmax_t)nl_int_101_1);
    if (!(nl_binary_101)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_element_105 = 4;
    const uint8_t nl_element_106 = 5;
    const uint8_t nl_element_107 = 6;
    const nl_type_10 nl_array_104 = { .elements = { nl_element_105, nl_element_106, nl_element_107, } };
    nl_type_10 nl_local_31 = nl_array_104;
    (void)nl_local_31;
    uint8_t nl_loan_result_110;
    {
        nl_type_10 *const nl_local_32 = &nl_local_31;
        (void)nl_local_32;
        nl_type_10 *const nl_actual_112_0 = nl_local_32;
        const size_t nl_actual_112_1 = ((size_t)UINTMAX_C(1));
        const size_t nl_actual_112_2 = ((size_t)UINTMAX_C(26));
        const uint8_t nl_actual_112_3 = 123;
        const uint8_t nl_call_112 = nl_fn_10(nl_actual_112_0, nl_actual_112_1, nl_actual_112_2, nl_actual_112_3);
        nl_loan_result_110 = nl_call_112;
    }
    const uint8_t nl_local_38 = nl_loan_result_110;
    (void)nl_local_38;
    const uint8_t nl_int_121_0 = nl_local_38;
    const uint8_t nl_int_121_1 = 7;
    const _Bool nl_binary_121 = (_Bool)((uintmax_t)nl_int_121_0 == (uintmax_t)nl_int_121_1);
    if (!(nl_binary_121)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint8_t nl_loan_result_124;
    {
        const nl_type_10 *const nl_local_39 = &nl_local_31;
        (void)nl_local_39;
        const nl_type_10 *const nl_actual_127_0 = nl_local_39;
        const nl_read_span_type_10 nl_span_127 = { nl_actual_127_0->elements, 3 };
        (void)nl_span_127;
        const nl_read_span_type_10 nl_actual_129_0 = nl_span_127;
        const size_t nl_actual_129_1 = ((size_t)UINTMAX_C(2));
        const uint8_t *const nl_span_129 = nl_actual_129_0.data + nl_actual_129_1;
        (void)nl_span_129;
        const uint8_t nl_read_130 = *nl_span_129;
        nl_loan_result_124 = nl_read_130;
    }
    const uint8_t nl_local_40 = nl_loan_result_124;
    (void)nl_local_40;
    const uint8_t nl_int_135_0 = nl_local_40;
    const uint8_t nl_int_135_1 = 6;
    const _Bool nl_binary_135 = (_Bool)((uintmax_t)nl_int_135_0 == (uintmax_t)nl_int_135_1);
    if (!(nl_binary_135)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_element_139 = 4;
    const uint8_t nl_element_140 = 5;
    const uint8_t nl_element_141 = 6;
    const nl_type_10 nl_array_138 = { .elements = { nl_element_139, nl_element_140, nl_element_141, } };
    nl_type_10 nl_local_41 = nl_array_138;
    (void)nl_local_41;
    uint8_t nl_loan_result_144;
    {
        nl_type_10 *const nl_local_42 = &nl_local_41;
        (void)nl_local_42;
        nl_type_10 *const nl_actual_146_0 = nl_local_42;
        const size_t nl_actual_146_1 = ((size_t)UINTMAX_C(2));
        const size_t nl_actual_146_2 = ((size_t)UINTMAX_C(33));
        const uint8_t nl_actual_146_3 = 163;
        const uint8_t nl_call_146 = nl_fn_10(nl_actual_146_0, nl_actual_146_1, nl_actual_146_2, nl_actual_146_3);
        nl_loan_result_144 = nl_call_146;
    }
    const uint8_t nl_local_48 = nl_loan_result_144;
    (void)nl_local_48;
    const uint8_t nl_int_155_0 = nl_local_48;
    const uint8_t nl_int_155_1 = 7;
    const _Bool nl_binary_155 = (_Bool)((uintmax_t)nl_int_155_0 == (uintmax_t)nl_int_155_1);
    if (!(nl_binary_155)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint8_t nl_loan_result_158;
    {
        const nl_type_10 *const nl_local_49 = &nl_local_41;
        (void)nl_local_49;
        const nl_type_10 *const nl_actual_161_0 = nl_local_49;
        const nl_read_span_type_10 nl_span_161 = { nl_actual_161_0->elements, 3 };
        (void)nl_span_161;
        const nl_read_span_type_10 nl_actual_163_0 = nl_span_161;
        const size_t nl_actual_163_1 = ((size_t)UINTMAX_C(2));
        const uint8_t *const nl_span_163 = nl_actual_163_0.data + nl_actual_163_1;
        (void)nl_span_163;
        const uint8_t nl_read_164 = *nl_span_163;
        nl_loan_result_158 = nl_read_164;
    }
    const uint8_t nl_local_50 = nl_loan_result_158;
    (void)nl_local_50;
    const uint8_t nl_int_169_0 = nl_local_50;
    const uint8_t nl_int_169_1 = 0;
    const _Bool nl_binary_169 = (_Bool)((uintmax_t)nl_int_169_0 == (uintmax_t)nl_int_169_1);
    if (!(nl_binary_169)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_element_173 = 4;
    const uint8_t nl_element_174 = 5;
    const uint8_t nl_element_175 = 6;
    const nl_type_10 nl_array_172 = { .elements = { nl_element_173, nl_element_174, nl_element_175, } };
    nl_type_10 nl_local_51 = nl_array_172;
    (void)nl_local_51;
    uint8_t nl_loan_result_178;
    {
        nl_type_10 *const nl_local_52 = &nl_local_51;
        (void)nl_local_52;
        nl_type_10 *const nl_actual_180_0 = nl_local_52;
        const size_t nl_actual_180_1 = ((size_t)UINTMAX_C(1));
        const size_t nl_actual_180_2 = ((size_t)UINTMAX_C(40));
        const uint8_t nl_actual_180_3 = 203;
        const uint8_t nl_call_180 = nl_fn_10(nl_actual_180_0, nl_actual_180_1, nl_actual_180_2, nl_actual_180_3);
        nl_loan_result_178 = nl_call_180;
    }
    const uint8_t nl_local_58 = nl_loan_result_178;
    (void)nl_local_58;
    const uint8_t nl_int_189_0 = nl_local_58;
    const uint8_t nl_int_189_1 = 7;
    const _Bool nl_binary_189 = (_Bool)((uintmax_t)nl_int_189_0 == (uintmax_t)nl_int_189_1);
    if (!(nl_binary_189)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint8_t nl_loan_result_192;
    {
        const nl_type_10 *const nl_local_59 = &nl_local_51;
        (void)nl_local_59;
        const nl_type_10 *const nl_actual_195_0 = nl_local_59;
        const nl_read_span_type_10 nl_span_195 = { nl_actual_195_0->elements, 3 };
        (void)nl_span_195;
        const nl_read_span_type_10 nl_actual_197_0 = nl_span_195;
        const size_t nl_actual_197_1 = ((size_t)UINTMAX_C(2));
        const uint8_t *const nl_span_197 = nl_actual_197_0.data + nl_actual_197_1;
        (void)nl_span_197;
        const uint8_t nl_read_198 = *nl_span_197;
        nl_loan_result_192 = nl_read_198;
    }
    const uint8_t nl_local_60 = nl_loan_result_192;
    (void)nl_local_60;
    const uint8_t nl_int_203_0 = nl_local_60;
    const uint8_t nl_int_203_1 = 6;
    const _Bool nl_binary_203 = (_Bool)((uintmax_t)nl_int_203_0 == (uintmax_t)nl_int_203_1);
    if (!(nl_binary_203)) {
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
