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
typedef struct { uint8_t tag; union { uint8_t variant_1; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_1) == 1 && sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1, "NewLang payload target layout");
typedef struct { nl_type_10 elements[2]; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 4 && _Alignof(nl_type_11) == 1, "NewLang Array target layout");
typedef struct { const nl_type_10 *data; size_t length; } nl_read_span_type_11;
typedef struct { nl_type_10 *data; size_t length; } nl_write_span_type_11;
static uint8_t nl_fn_11(const nl_type_11 nl_local_4, const size_t nl_local_5);
static void nl_fn_10(void);

static uint8_t nl_fn_11(const nl_type_11 nl_local_4, const size_t nl_local_5)
{
    (void)nl_local_4;
    (void)nl_local_5;
    uint8_t nl_loan_result_2;
    {
        const nl_type_11 *const nl_local_6 = &nl_local_4;
        (void)nl_local_6;
        const nl_type_11 *const nl_actual_5_0 = nl_local_6;
        const nl_read_span_type_11 nl_span_5 = { nl_actual_5_0->elements, 2 };
        (void)nl_span_5;
        const nl_read_span_type_11 nl_local_7 = nl_span_5;
        (void)nl_local_7;
        const nl_read_span_type_11 nl_actual_9_0 = nl_local_7;
        const size_t nl_span_length_9 = nl_actual_9_0.length;
        const size_t nl_local_8 = nl_span_length_9;
        (void)nl_local_8;
        uint8_t nl_loop_value_13;
        size_t nl_loop_carry_13 = nl_local_5;
        for (;;) {
            const size_t nl_local_9 = nl_loop_carry_13;
            (void)nl_local_9;
            const _Bool nl_binary_4 = nl_local_9 < nl_local_8;
            if (nl_binary_4) {
                const nl_read_span_type_11 nl_actual_4_0 = nl_local_7;
                const size_t nl_actual_4_1 = ((size_t)UINTMAX_C(1));
                const nl_type_10 *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
                (void)nl_span_4;
                const nl_type_10 nl_read_5 = *nl_span_4;
                const nl_type_10 nl_local_10 = nl_read_5;
                (void)nl_local_10;
                const nl_type_10 nl_matched_4_9 = nl_local_10;
                uint8_t nl_match_value_4_9;
                switch (nl_matched_4_9.tag) {
                case 1: {
                    const uint8_t nl_local_11 = nl_matched_4_9.variant_1;
                    (void)nl_local_11;
                    nl_match_value_4_9 = nl_local_11;
                    break;
                }
                case 2: {
                    nl_match_value_4_9 = 93;
                    break;
                }
                default: abort();
                }
                const uint8_t nl_local_11 = nl_match_value_4_9;
                (void)nl_local_11;
                const uint8_t nl_int_14_0 = nl_local_11;
                const uint8_t nl_int_14_1 = 0;
                const _Bool nl_binary_14 = (_Bool)((uintmax_t)nl_int_14_0 == (uintmax_t)nl_int_14_1);
                if (nl_binary_14) {
                    const size_t nl_int_4_0 = nl_local_9;
                    const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                    const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                    const size_t nl_loop_next_5_0 = nl_binary_4;
                    nl_loop_carry_13 = nl_loop_next_5_0;
                    continue;
                } else {
                    nl_loop_value_13 = nl_local_11;
                    break;
                }
            } else {
                nl_loop_value_13 = 17;
                break;
            }
        }
        nl_loan_result_2 = nl_loop_value_13;
    }
    const uint8_t nl_local_9 = nl_loan_result_2;
    (void)nl_local_9;
    nl_type_10 nl_result_17 = {.tag = 1, .variant_1 = nl_local_9};
    const nl_type_10 nl_local_10 = nl_result_17;
    (void)nl_local_10;
    const nl_type_10 nl_matched_1_21 = nl_local_10;
    uint8_t nl_match_value_1_21;
    switch (nl_matched_1_21.tag) {
    case 1: {
        const uint8_t nl_local_11 = nl_matched_1_21.variant_1;
        (void)nl_local_11;
        nl_match_value_1_21 = nl_local_11;
        break;
    }
    case 2: {
        nl_match_value_1_21 = 113;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_21;
}

static void nl_fn_10(void)
{
    nl_type_10 nl_result_4 = {.tag = 1, .variant_1 = 101};
    const nl_type_10 nl_element_4 = nl_result_4;
    nl_type_10 nl_result_6 = {.tag = 1, .variant_1 = 0};
    const nl_type_10 nl_element_6 = nl_result_6;
    const nl_type_11 nl_array_2 = { .elements = { nl_element_4, nl_element_6, } };
    const nl_type_11 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    nl_type_10 nl_result_11 = {.tag = 1, .variant_1 = 102};
    const nl_type_10 nl_element_11 = nl_result_11;
    nl_type_10 nl_result_13 = {.tag = 1, .variant_1 = 58};
    const nl_type_10 nl_element_13 = nl_result_13;
    const nl_type_11 nl_array_9 = { .elements = { nl_element_11, nl_element_13, } };
    const nl_type_11 nl_local_2 = nl_array_9;
    (void)nl_local_2;
    nl_type_10 nl_result_18 = {.tag = 1, .variant_1 = 103};
    const nl_type_10 nl_element_18 = nl_result_18;
    nl_type_10 nl_result_19 = {.tag = 2};
    const nl_type_10 nl_element_19 = nl_result_19;
    const nl_type_11 nl_array_16 = { .elements = { nl_element_18, nl_element_19, } };
    const nl_type_11 nl_local_3 = nl_array_16;
    (void)nl_local_3;
    const nl_type_11 nl_actual_22_0 = nl_local_1;
    const size_t nl_actual_22_1 = ((size_t)UINTMAX_C(0));
    const uint8_t nl_call_22 = nl_fn_11(nl_actual_22_0, nl_actual_22_1);
    const uint8_t nl_local_11 = nl_call_22;
    (void)nl_local_11;
    const nl_type_11 nl_actual_27_0 = nl_local_2;
    const size_t nl_actual_27_1 = ((size_t)UINTMAX_C(0));
    const uint8_t nl_call_27 = nl_fn_11(nl_actual_27_0, nl_actual_27_1);
    const uint8_t nl_local_19 = nl_call_27;
    (void)nl_local_19;
    const nl_type_11 nl_actual_32_0 = nl_local_3;
    const size_t nl_actual_32_1 = ((size_t)UINTMAX_C(0));
    const uint8_t nl_call_32 = nl_fn_11(nl_actual_32_0, nl_actual_32_1);
    const uint8_t nl_local_27 = nl_call_32;
    (void)nl_local_27;
    const uint8_t nl_int_39_0 = nl_local_11;
    const uint8_t nl_int_39_1 = 17;
    const _Bool nl_binary_39 = (_Bool)((uintmax_t)nl_int_39_0 == (uintmax_t)nl_int_39_1);
    if (!(nl_binary_39)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_44_0 = nl_local_19;
    const uint8_t nl_int_44_1 = 58;
    const _Bool nl_binary_44 = (_Bool)((uintmax_t)nl_int_44_0 == (uintmax_t)nl_int_44_1);
    if (!(nl_binary_44)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_49_0 = nl_local_27;
    const uint8_t nl_int_49_1 = 93;
    const _Bool nl_binary_49 = (_Bool)((uintmax_t)nl_int_49_0 == (uintmax_t)nl_int_49_1);
    if (!(nl_binary_49)) {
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
