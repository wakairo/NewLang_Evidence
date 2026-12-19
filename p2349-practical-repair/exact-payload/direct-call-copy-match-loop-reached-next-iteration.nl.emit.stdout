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
typedef struct { uint8_t tag; union { uint8_t some; }; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 2 && _Alignof(nl_type_11) == 1 && offsetof(nl_type_11, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_11, some) == 1 && sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1, "NewLang payload target layout");
typedef struct { uint8_t elements[3]; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 3 && _Alignof(nl_type_10) == 1, "NewLang Array target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_10;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_10;
static nl_type_11 nl_fn_10(const uint8_t nl_local_8);
static nl_type_11 nl_fn_12(const nl_type_10 nl_local_2, const size_t nl_local_3);
static void nl_fn_11(void);

static nl_type_11 nl_fn_10(const uint8_t nl_local_8)
{
    (void)nl_local_8;
    const uint8_t nl_int_4_0 = nl_local_8;
    const uint8_t nl_int_4_1 = 0;
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
    nl_type_11 nl_if_value_1_5;
    if (nl_binary_4) {
        nl_type_11 nl_result_2 = {.tag = 1};
        nl_if_value_1_5 = nl_result_2;
    } else {
        nl_type_11 nl_result_3 = {.tag = 2, .some = nl_local_8};
        nl_if_value_1_5 = nl_result_3;
    }
    return nl_if_value_1_5;
}

static nl_type_11 nl_fn_12(const nl_type_10 nl_local_2, const size_t nl_local_3)
{
    (void)nl_local_2;
    (void)nl_local_3;
    nl_type_11 nl_loan_result_2;
    {
        const nl_type_10 *const nl_local_4 = &nl_local_2;
        (void)nl_local_4;
        const nl_type_10 *const nl_actual_5_0 = nl_local_4;
        const nl_read_span_type_10 nl_span_5 = { nl_actual_5_0->elements, 3 };
        (void)nl_span_5;
        const nl_read_span_type_10 nl_local_5 = nl_span_5;
        (void)nl_local_5;
        const nl_read_span_type_10 nl_actual_9_0 = nl_local_5;
        const size_t nl_span_length_9 = nl_actual_9_0.length;
        const size_t nl_local_6 = nl_span_length_9;
        (void)nl_local_6;
        uint8_t nl_loop_value_13;
        size_t nl_loop_carry_13 = nl_local_3;
        for (;;) {
            const size_t nl_local_7 = nl_loop_carry_13;
            (void)nl_local_7;
            const _Bool nl_binary_4 = nl_local_7 < nl_local_6;
            if (nl_binary_4) {
                const nl_read_span_type_10 nl_actual_5_0 = nl_local_5;
                const size_t nl_actual_5_1 = nl_local_7;
                const uint8_t *const nl_span_5 = nl_actual_5_0.data + nl_actual_5_1;
                (void)nl_span_5;
                const uint8_t nl_read_6 = *nl_span_5;
                const uint8_t nl_actual_2_0 = nl_read_6;
                const nl_type_11 nl_call_2 = nl_fn_10(nl_actual_2_0);
                const nl_type_11 nl_local_9 = nl_call_2;
                (void)nl_local_9;
                const nl_type_11 nl_matched_4_10 = nl_local_9;
                uint8_t nl_match_value_4_10;
                switch (nl_matched_4_10.tag) {
                case 2: {
                    const uint8_t nl_local_10 = nl_matched_4_10.some;
                    (void)nl_local_10;
                    nl_match_value_4_10 = nl_local_10;
                    break;
                }
                case 1: {
                    nl_match_value_4_10 = 0;
                    break;
                }
                default: abort();
                }
                const uint8_t nl_local_10 = nl_match_value_4_10;
                (void)nl_local_10;
                const uint8_t nl_int_15_0 = nl_local_10;
                const uint8_t nl_int_15_1 = 0;
                const _Bool nl_binary_15 = (_Bool)((uintmax_t)nl_int_15_0 == (uintmax_t)nl_int_15_1);
                if (nl_binary_15) {
                    const size_t nl_int_4_0 = nl_local_7;
                    const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                    const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                    const size_t nl_loop_next_5_0 = nl_binary_4;
                    nl_loop_carry_13 = nl_loop_next_5_0;
                    continue;
                } else {
                    nl_loop_value_13 = nl_local_10;
                    break;
                }
            } else {
                nl_loop_value_13 = 0;
                break;
            }
        }
        const uint8_t nl_local_7 = nl_loop_value_13;
        (void)nl_local_7;
        const uint8_t nl_int_18_0 = nl_local_7;
        const uint8_t nl_int_18_1 = 0;
        const _Bool nl_binary_18 = (_Bool)((uintmax_t)nl_int_18_0 == (uintmax_t)nl_int_18_1);
        nl_type_11 nl_if_value_2_19;
        if (nl_binary_18) {
            nl_type_11 nl_result_2 = {.tag = 1};
            nl_if_value_2_19 = nl_result_2;
        } else {
            nl_type_11 nl_result_3 = {.tag = 2, .some = nl_local_7};
            nl_if_value_2_19 = nl_result_3;
        }
        nl_loan_result_2 = nl_if_value_2_19;
    }
    const nl_type_11 nl_local_8 = nl_loan_result_2;
    (void)nl_local_8;
    return nl_local_8;
}

static void nl_fn_11(void)
{
    const uint8_t nl_element_3 = 0;
    const uint8_t nl_element_4 = 83;
    const uint8_t nl_element_5 = 12;
    const nl_type_10 nl_array_2 = { .elements = { nl_element_3, nl_element_4, nl_element_5, } };
    const nl_type_10 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    const nl_type_10 nl_actual_8_0 = nl_local_1;
    const size_t nl_actual_8_1 = ((size_t)UINTMAX_C(0));
    const nl_type_11 nl_call_8 = nl_fn_12(nl_actual_8_0, nl_actual_8_1);
    const nl_type_11 nl_local_9 = nl_call_8;
    (void)nl_local_9;
    const nl_type_11 nl_matched_1_14 = nl_local_9;
    uint8_t nl_match_value_1_14;
    switch (nl_matched_1_14.tag) {
    case 2: {
        const uint8_t nl_local_10 = nl_matched_1_14.some;
        (void)nl_local_10;
        nl_match_value_1_14 = nl_local_10;
        break;
    }
    case 1: {
        nl_match_value_1_14 = 211;
        break;
    }
    default: abort();
    }
    const uint8_t nl_local_10 = nl_match_value_1_14;
    (void)nl_local_10;
    const nl_type_10 nl_actual_17_0 = nl_local_1;
    const size_t nl_actual_17_1 = ((size_t)UINTMAX_C(3));
    const nl_type_11 nl_call_17 = nl_fn_12(nl_actual_17_0, nl_actual_17_1);
    const nl_type_11 nl_local_18 = nl_call_17;
    (void)nl_local_18;
    const nl_type_11 nl_matched_1_23 = nl_local_18;
    uint8_t nl_match_value_1_23;
    switch (nl_matched_1_23.tag) {
    case 2: {
        const uint8_t nl_local_19 = nl_matched_1_23.some;
        (void)nl_local_19;
        nl_match_value_1_23 = nl_local_19;
        break;
    }
    case 1: {
        nl_match_value_1_23 = 211;
        break;
    }
    default: abort();
    }
    const uint8_t nl_local_19 = nl_match_value_1_23;
    (void)nl_local_19;
    const uint8_t nl_int_28_0 = nl_local_10;
    const uint8_t nl_int_28_1 = 83;
    const _Bool nl_binary_28 = (_Bool)((uintmax_t)nl_int_28_0 == (uintmax_t)nl_int_28_1);
    if (!(nl_binary_28)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_33_0 = nl_local_19;
    const uint8_t nl_int_33_1 = 211;
    const _Bool nl_binary_33 = (_Bool)((uintmax_t)nl_int_33_0 == (uintmax_t)nl_int_33_1);
    if (!(nl_binary_33)) {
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
