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
typedef struct { uint8_t tag; union { uint8_t ok; uint8_t err; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, ok) == 1 && sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1, "NewLang payload target layout");
_Static_assert(offsetof(nl_type_10, err) == 1 && sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1, "NewLang payload target layout");
typedef struct { nl_type_10 elements[2]; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 4 && _Alignof(nl_type_11) == 1, "NewLang Array target layout");
typedef struct { const nl_type_10 *data; size_t length; } nl_read_span_type_11;
typedef struct { nl_type_10 *data; size_t length; } nl_write_span_type_11;
static uint8_t nl_fn_10(const nl_type_11 nl_local_2, const size_t nl_local_3);
static void nl_fn_11(void);

static uint8_t nl_fn_10(const nl_type_11 nl_local_2, const size_t nl_local_3)
{
    (void)nl_local_2;
    (void)nl_local_3;
    nl_type_10 nl_loan_result_2;
    {
        const nl_type_11 *const nl_local_4 = &nl_local_2;
        (void)nl_local_4;
        const nl_type_11 *const nl_actual_5_0 = nl_local_4;
        const nl_read_span_type_11 nl_span_5 = { nl_actual_5_0->elements, 2 };
        (void)nl_span_5;
        const nl_read_span_type_11 nl_local_5 = nl_span_5;
        (void)nl_local_5;
        const size_t nl_int_11_0 = nl_local_3;
        const nl_read_span_type_11 nl_actual_10_0 = nl_local_5;
        const size_t nl_span_length_10 = nl_actual_10_0.length;
        const size_t nl_int_11_1 = nl_span_length_10;
        const _Bool nl_binary_11 = (_Bool)((uintmax_t)nl_int_11_0 < (uintmax_t)nl_int_11_1);
        nl_type_10 nl_if_value_2_12;
        if (nl_binary_11) {
            const nl_read_span_type_11 nl_actual_4_0 = nl_local_5;
            const size_t nl_actual_4_1 = nl_local_3;
            const nl_type_10 *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
            (void)nl_span_4;
            const nl_type_10 nl_read_5 = *nl_span_4;
            const nl_type_10 nl_local_6 = nl_read_5;
            (void)nl_local_6;
            const nl_type_10 nl_matched_3_9 = nl_local_6;
            nl_type_10 nl_match_value_3_9;
            switch (nl_matched_3_9.tag) {
            case 1: {
                const uint8_t nl_local_7 = nl_matched_3_9.ok;
                (void)nl_local_7;
                nl_type_10 nl_result_3 = {.tag = 1, .ok = nl_local_7};
                nl_match_value_3_9 = nl_result_3;
                break;
            }
            case 2: {
                const uint8_t nl_local_7 = nl_matched_3_9.err;
                (void)nl_local_7;
                nl_type_10 nl_result_3 = {.tag = 2, .err = nl_local_7};
                nl_match_value_3_9 = nl_result_3;
                break;
            }
            default: abort();
            }
            nl_if_value_2_12 = nl_match_value_3_9;
        } else {
            nl_type_10 nl_result_3 = {.tag = 2, .err = 79};
            nl_if_value_2_12 = nl_result_3;
        }
        nl_loan_result_2 = nl_if_value_2_12;
    }
    const nl_type_10 nl_local_6 = nl_loan_result_2;
    (void)nl_local_6;
    const nl_type_10 nl_matched_1_16 = nl_local_6;
    uint8_t nl_match_value_1_16;
    switch (nl_matched_1_16.tag) {
    case 1: {
        const uint8_t nl_local_7 = nl_matched_1_16.ok;
        (void)nl_local_7;
        nl_match_value_1_16 = nl_local_7;
        break;
    }
    case 2: {
        const uint8_t nl_local_7 = nl_matched_1_16.err;
        (void)nl_local_7;
        nl_match_value_1_16 = nl_local_7;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_16;
}

static void nl_fn_11(void)
{
    nl_type_10 nl_result_4 = {.tag = 2, .err = 79};
    const nl_type_10 nl_element_4 = nl_result_4;
    nl_type_10 nl_result_6 = {.tag = 1, .ok = 47};
    const nl_type_10 nl_element_6 = nl_result_6;
    const nl_type_11 nl_array_2 = { .elements = { nl_element_4, nl_element_6, } };
    const nl_type_11 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    const nl_type_11 nl_actual_9_0 = nl_local_1;
    const size_t nl_actual_9_1 = ((size_t)UINTMAX_C(1));
    const uint8_t nl_call_9 = nl_fn_10(nl_actual_9_0, nl_actual_9_1);
    const uint8_t nl_local_7 = nl_call_9;
    (void)nl_local_7;
    const uint8_t nl_int_16_0 = nl_local_7;
    const uint8_t nl_int_16_1 = 47;
    const _Bool nl_binary_16 = (_Bool)((uintmax_t)nl_int_16_0 == (uintmax_t)nl_int_16_1);
    if (!(nl_binary_16)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_11 nl_actual_19_0 = nl_local_1;
    const size_t nl_actual_19_1 = ((size_t)UINTMAX_C(0));
    const uint8_t nl_call_19 = nl_fn_10(nl_actual_19_0, nl_actual_19_1);
    const uint8_t nl_local_13 = nl_call_19;
    (void)nl_local_13;
    const uint8_t nl_int_26_0 = nl_local_13;
    const uint8_t nl_int_26_1 = 79;
    const _Bool nl_binary_26 = (_Bool)((uintmax_t)nl_int_26_0 == (uintmax_t)nl_int_26_1);
    if (!(nl_binary_26)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_11 nl_actual_29_0 = nl_local_1;
    const size_t nl_actual_29_1 = ((size_t)UINTMAX_C(2));
    const uint8_t nl_call_29 = nl_fn_10(nl_actual_29_0, nl_actual_29_1);
    const uint8_t nl_local_19 = nl_call_29;
    (void)nl_local_19;
    const uint8_t nl_int_36_0 = nl_local_19;
    const uint8_t nl_int_36_1 = 79;
    const _Bool nl_binary_36 = (_Bool)((uintmax_t)nl_int_36_0 == (uintmax_t)nl_int_36_1);
    if (!(nl_binary_36)) {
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
