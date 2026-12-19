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
typedef struct { uint8_t tag; union { uint8_t some; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, some) == 1 && sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1, "NewLang payload target layout");
typedef struct { nl_type_10 elements[4]; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 8 && _Alignof(nl_type_11) == 1, "NewLang Array target layout");
typedef struct { const nl_type_10 *data; size_t length; } nl_read_span_type_11;
typedef struct { nl_type_10 *data; size_t length; } nl_write_span_type_11;
static uint8_t nl_fn_12(const nl_type_10 nl_local_7);
static uint8_t nl_fn_10(const nl_type_11 nl_local_2, const size_t nl_local_3);
static void nl_fn_11(void);

static uint8_t nl_fn_12(const nl_type_10 nl_local_7)
{
    (void)nl_local_7;
    const nl_type_10 nl_matched_1_3 = nl_local_7;
    uint8_t nl_match_value_1_3;
    switch (nl_matched_1_3.tag) {
    case 2: {
        const uint8_t nl_local_8 = nl_matched_1_3.some;
        (void)nl_local_8;
        nl_match_value_1_3 = nl_local_8;
        break;
    }
    case 1: {
        nl_match_value_1_3 = 79;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_3;
}

static uint8_t nl_fn_10(const nl_type_11 nl_local_2, const size_t nl_local_3)
{
    (void)nl_local_2;
    (void)nl_local_3;
    uint8_t nl_loan_result_2;
    {
        const nl_type_11 *const nl_local_4 = &nl_local_2;
        (void)nl_local_4;
        const nl_type_11 *const nl_actual_5_0 = nl_local_4;
        const nl_read_span_type_11 nl_span_5 = { nl_actual_5_0->elements, 4 };
        (void)nl_span_5;
        const nl_read_span_type_11 nl_local_5 = nl_span_5;
        (void)nl_local_5;
        size_t nl_loop_value_9;
        size_t nl_loop_carry_9 = nl_local_3;
        for (;;) {
            const size_t nl_local_6 = nl_loop_carry_9;
            (void)nl_local_6;
            const size_t nl_int_5_0 = nl_local_6;
            const nl_read_span_type_11 nl_actual_4_0 = nl_local_5;
            const size_t nl_span_length_4 = nl_actual_4_0.length;
            const size_t nl_int_5_1 = nl_span_length_4;
            const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
            if (nl_binary_5) {
                const nl_read_span_type_11 nl_actual_5_0 = nl_local_5;
                const size_t nl_actual_5_1 = nl_local_6;
                const nl_type_10 *const nl_span_5 = nl_actual_5_0.data + nl_actual_5_1;
                (void)nl_span_5;
                const nl_type_10 nl_read_6 = *nl_span_5;
                const nl_type_10 nl_actual_2_0 = nl_read_6;
                const uint8_t nl_call_2 = nl_fn_12(nl_actual_2_0);
                const uint8_t nl_local_8 = nl_call_2;
                (void)nl_local_8;
                const uint8_t nl_int_11_0 = nl_local_8;
                const uint8_t nl_int_11_1 = 0;
                const _Bool nl_binary_11 = (_Bool)((uintmax_t)nl_int_11_0 == (uintmax_t)nl_int_11_1);
                if (nl_binary_11) {
                    const size_t nl_int_4_0 = nl_local_6;
                    const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                    const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                    const size_t nl_loop_next_5_0 = nl_binary_4;
                    nl_loop_carry_9 = nl_loop_next_5_0;
                    continue;
                } else {
                    nl_loop_value_9 = nl_local_6;
                    break;
                }
            } else {
                nl_loop_value_9 = nl_local_6;
                break;
            }
        }
        const size_t nl_local_6 = nl_loop_value_9;
        (void)nl_local_6;
        const size_t nl_int_15_0 = nl_local_6;
        const nl_read_span_type_11 nl_actual_14_0 = nl_local_5;
        const size_t nl_span_length_14 = nl_actual_14_0.length;
        const size_t nl_int_15_1 = nl_span_length_14;
        const _Bool nl_binary_15 = (_Bool)((uintmax_t)nl_int_15_0 < (uintmax_t)nl_int_15_1);
        uint8_t nl_if_value_2_16;
        if (nl_binary_15) {
            const nl_read_span_type_11 nl_actual_4_0 = nl_local_5;
            const size_t nl_actual_4_1 = nl_local_6;
            const nl_type_10 *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
            (void)nl_span_4;
            const nl_type_10 nl_read_5 = *nl_span_4;
            const nl_type_10 nl_local_7 = nl_read_5;
            (void)nl_local_7;
            const nl_type_10 nl_matched_3_9 = nl_local_7;
            uint8_t nl_match_value_3_9;
            switch (nl_matched_3_9.tag) {
            case 2: {
                const uint8_t nl_local_8 = nl_matched_3_9.some;
                (void)nl_local_8;
                nl_match_value_3_9 = nl_local_8;
                break;
            }
            case 1: {
                nl_match_value_3_9 = 79;
                break;
            }
            default: abort();
            }
            nl_if_value_2_16 = nl_match_value_3_9;
        } else {
            nl_if_value_2_16 = 11;
        }
        nl_loan_result_2 = nl_if_value_2_16;
    }
    const uint8_t nl_local_7 = nl_loan_result_2;
    (void)nl_local_7;
    const uint8_t nl_int_21_0 = nl_local_7;
    const uint8_t nl_int_21_1 = 11;
    const _Bool nl_binary_21 = (_Bool)((uintmax_t)nl_int_21_0 == (uintmax_t)nl_int_21_1);
    nl_type_10 nl_if_value_1_22;
    if (nl_binary_21) {
        nl_type_10 nl_result_2 = {.tag = 1};
        nl_if_value_1_22 = nl_result_2;
    } else {
        nl_type_10 nl_result_3 = {.tag = 2, .some = nl_local_7};
        nl_if_value_1_22 = nl_result_3;
    }
    const nl_type_10 nl_local_8 = nl_if_value_1_22;
    (void)nl_local_8;
    const nl_type_10 nl_matched_1_26 = nl_local_8;
    uint8_t nl_match_value_1_26;
    switch (nl_matched_1_26.tag) {
    case 2: {
        const uint8_t nl_local_9 = nl_matched_1_26.some;
        (void)nl_local_9;
        nl_match_value_1_26 = nl_local_9;
        break;
    }
    case 1: {
        nl_match_value_1_26 = 79;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_26;
}

static void nl_fn_11(void)
{
    nl_type_10 nl_result_3 = {.tag = 1};
    const nl_type_10 nl_element_3 = nl_result_3;
    nl_type_10 nl_result_5 = {.tag = 2, .some = 47};
    const nl_type_10 nl_element_5 = nl_result_5;
    nl_type_10 nl_result_6 = {.tag = 1};
    const nl_type_10 nl_element_6 = nl_result_6;
    nl_type_10 nl_result_7 = {.tag = 1};
    const nl_type_10 nl_element_7 = nl_result_7;
    const nl_type_11 nl_array_2 = { .elements = { nl_element_3, nl_element_5, nl_element_6, nl_element_7, } };
    const nl_type_11 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    const nl_type_11 nl_actual_10_0 = nl_local_1;
    const size_t nl_actual_10_1 = ((size_t)UINTMAX_C(1));
    const uint8_t nl_call_10 = nl_fn_10(nl_actual_10_0, nl_actual_10_1);
    const uint8_t nl_local_9 = nl_call_10;
    (void)nl_local_9;
    const uint8_t nl_int_17_0 = nl_local_9;
    const uint8_t nl_int_17_1 = 47;
    const _Bool nl_binary_17 = (_Bool)((uintmax_t)nl_int_17_0 == (uintmax_t)nl_int_17_1);
    if (!(nl_binary_17)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_11 nl_actual_20_0 = nl_local_1;
    const size_t nl_actual_20_1 = ((size_t)UINTMAX_C(0));
    const uint8_t nl_call_20 = nl_fn_10(nl_actual_20_0, nl_actual_20_1);
    const uint8_t nl_local_17 = nl_call_20;
    (void)nl_local_17;
    const uint8_t nl_int_27_0 = nl_local_17;
    const uint8_t nl_int_27_1 = 79;
    const _Bool nl_binary_27 = (_Bool)((uintmax_t)nl_int_27_0 == (uintmax_t)nl_int_27_1);
    if (!(nl_binary_27)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_11 nl_actual_30_0 = nl_local_1;
    const size_t nl_actual_30_1 = ((size_t)UINTMAX_C(4));
    const uint8_t nl_call_30 = nl_fn_10(nl_actual_30_0, nl_actual_30_1);
    const uint8_t nl_local_25 = nl_call_30;
    (void)nl_local_25;
    const uint8_t nl_int_37_0 = nl_local_25;
    const uint8_t nl_int_37_1 = 79;
    const _Bool nl_binary_37 = (_Bool)((uintmax_t)nl_int_37_0 == (uintmax_t)nl_int_37_1);
    if (!(nl_binary_37)) {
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
