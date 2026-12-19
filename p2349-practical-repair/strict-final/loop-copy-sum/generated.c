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
typedef struct { nl_type_10 elements[3]; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 6 && _Alignof(nl_type_11) == 1, "NewLang Array target layout");
typedef struct { const nl_type_10 *data; size_t length; } nl_read_span_type_11;
typedef struct { nl_type_10 *data; size_t length; } nl_write_span_type_11;
static nl_type_10 nl_fn_11(const nl_type_11 nl_local_2, const size_t nl_local_3);
static void nl_fn_10(void);

static nl_type_10 nl_fn_11(const nl_type_11 nl_local_2, const size_t nl_local_3)
{
    (void)nl_local_2;
    (void)nl_local_3;
    nl_type_10 nl_loan_result_2;
    {
        const nl_type_11 *const nl_local_4 = &nl_local_2;
        (void)nl_local_4;
        const nl_type_11 *const nl_actual_5_0 = nl_local_4;
        const nl_read_span_type_11 nl_span_5 = { nl_actual_5_0->elements, 3 };
        (void)nl_span_5;
        const nl_read_span_type_11 nl_local_5 = nl_span_5;
        (void)nl_local_5;
        const nl_read_span_type_11 nl_actual_9_0 = nl_local_5;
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
                const nl_read_span_type_11 nl_actual_4_0 = nl_local_5;
                const size_t nl_actual_4_1 = nl_local_7;
                const nl_type_10 *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
                (void)nl_span_4;
                const nl_type_10 nl_read_5 = *nl_span_4;
                const nl_type_10 nl_local_8 = nl_read_5;
                (void)nl_local_8;
                const nl_type_10 nl_matched_4_9 = nl_local_8;
                uint8_t nl_match_value_4_9;
                switch (nl_matched_4_9.tag) {
                case 2: {
                    const uint8_t nl_local_9 = nl_matched_4_9.some;
                    (void)nl_local_9;
                    nl_match_value_4_9 = nl_local_9;
                    break;
                }
                case 1: {
                    nl_match_value_4_9 = 0;
                    break;
                }
                default: abort();
                }
                const uint8_t nl_local_9 = nl_match_value_4_9;
                (void)nl_local_9;
                const uint8_t nl_int_14_0 = nl_local_9;
                const uint8_t nl_int_14_1 = 0;
                const _Bool nl_binary_14 = (_Bool)((uintmax_t)nl_int_14_0 == (uintmax_t)nl_int_14_1);
                if (nl_binary_14) {
                    const size_t nl_int_4_0 = nl_local_7;
                    const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                    const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                    const size_t nl_loop_next_5_0 = nl_binary_4;
                    nl_loop_carry_13 = nl_loop_next_5_0;
                    continue;
                } else {
                    nl_loop_value_13 = nl_local_9;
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
        nl_type_10 nl_if_value_2_19;
        if (nl_binary_18) {
            nl_type_10 nl_result_2 = {.tag = 1};
            nl_if_value_2_19 = nl_result_2;
        } else {
            nl_type_10 nl_result_3 = {.tag = 2, .some = nl_local_7};
            nl_if_value_2_19 = nl_result_3;
        }
        nl_loan_result_2 = nl_if_value_2_19;
    }
    const nl_type_10 nl_local_8 = nl_loan_result_2;
    (void)nl_local_8;
    return nl_local_8;
}

static void nl_fn_10(void)
{
    nl_type_10 nl_result_3 = {.tag = 1};
    const nl_type_10 nl_element_3 = nl_result_3;
    nl_type_10 nl_result_5 = {.tag = 2, .some = 83};
    const nl_type_10 nl_element_5 = nl_result_5;
    nl_type_10 nl_result_7 = {.tag = 2, .some = 12};
    const nl_type_10 nl_element_7 = nl_result_7;
    const nl_type_11 nl_array_2 = { .elements = { nl_element_3, nl_element_5, nl_element_7, } };
    const nl_type_11 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    const nl_type_11 nl_actual_10_0 = nl_local_1;
    const size_t nl_actual_10_1 = ((size_t)UINTMAX_C(0));
    const nl_type_10 nl_call_10 = nl_fn_11(nl_actual_10_0, nl_actual_10_1);
    const nl_type_10 nl_local_9 = nl_call_10;
    (void)nl_local_9;
    const nl_type_10 nl_matched_1_16 = nl_local_9;
    uint8_t nl_match_value_1_16;
    switch (nl_matched_1_16.tag) {
    case 2: {
        const uint8_t nl_local_10 = nl_matched_1_16.some;
        (void)nl_local_10;
        nl_match_value_1_16 = nl_local_10;
        break;
    }
    case 1: {
        nl_match_value_1_16 = 211;
        break;
    }
    default: abort();
    }
    const uint8_t nl_local_10 = nl_match_value_1_16;
    (void)nl_local_10;
    const nl_type_11 nl_actual_19_0 = nl_local_1;
    const size_t nl_actual_19_1 = ((size_t)UINTMAX_C(3));
    const nl_type_10 nl_call_19 = nl_fn_11(nl_actual_19_0, nl_actual_19_1);
    const nl_type_10 nl_local_18 = nl_call_19;
    (void)nl_local_18;
    const nl_type_10 nl_matched_1_25 = nl_local_18;
    uint8_t nl_match_value_1_25;
    switch (nl_matched_1_25.tag) {
    case 2: {
        const uint8_t nl_local_19 = nl_matched_1_25.some;
        (void)nl_local_19;
        nl_match_value_1_25 = nl_local_19;
        break;
    }
    case 1: {
        nl_match_value_1_25 = 211;
        break;
    }
    default: abort();
    }
    const uint8_t nl_local_19 = nl_match_value_1_25;
    (void)nl_local_19;
    const uint8_t nl_int_30_0 = nl_local_10;
    const uint8_t nl_int_30_1 = 83;
    const _Bool nl_binary_30 = (_Bool)((uintmax_t)nl_int_30_0 == (uintmax_t)nl_int_30_1);
    if (!(nl_binary_30)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_35_0 = nl_local_19;
    const uint8_t nl_int_35_1 = 211;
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
