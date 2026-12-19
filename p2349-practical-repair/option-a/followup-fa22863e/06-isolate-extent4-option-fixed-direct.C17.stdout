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
static uint8_t nl_fn_10(const nl_type_11 nl_local_2);
static void nl_fn_11(void);

static uint8_t nl_fn_10(const nl_type_11 nl_local_2)
{
    (void)nl_local_2;
    uint8_t nl_loan_result_2;
    {
        const nl_type_11 *const nl_local_3 = &nl_local_2;
        (void)nl_local_3;
        const nl_type_11 *const nl_actual_5_0 = nl_local_3;
        const nl_read_span_type_11 nl_span_5 = { nl_actual_5_0->elements, 4 };
        (void)nl_span_5;
        const nl_read_span_type_11 nl_local_4 = nl_span_5;
        (void)nl_local_4;
        const nl_read_span_type_11 nl_actual_10_0 = nl_local_4;
        const size_t nl_actual_10_1 = ((size_t)UINTMAX_C(1));
        const nl_type_10 *const nl_span_10 = nl_actual_10_0.data + nl_actual_10_1;
        (void)nl_span_10;
        const nl_type_10 nl_read_11 = *nl_span_10;
        const nl_type_10 nl_matched_2_12 = nl_read_11;
        uint8_t nl_match_value_2_12;
        switch (nl_matched_2_12.tag) {
        case 2: {
            const uint8_t nl_local_5 = nl_matched_2_12.some;
            (void)nl_local_5;
            nl_match_value_2_12 = nl_local_5;
            break;
        }
        case 1: {
            nl_match_value_2_12 = 79;
            break;
        }
        default: abort();
        }
        nl_loan_result_2 = nl_match_value_2_12;
    }
    const uint8_t nl_local_5 = nl_loan_result_2;
    (void)nl_local_5;
    const uint8_t nl_int_17_0 = nl_local_5;
    const uint8_t nl_int_17_1 = 11;
    const _Bool nl_binary_17 = (_Bool)((uintmax_t)nl_int_17_0 == (uintmax_t)nl_int_17_1);
    nl_type_10 nl_if_value_1_18;
    if (nl_binary_17) {
        nl_type_10 nl_result_2 = {.tag = 1};
        nl_if_value_1_18 = nl_result_2;
    } else {
        nl_type_10 nl_result_3 = {.tag = 2, .some = nl_local_5};
        nl_if_value_1_18 = nl_result_3;
    }
    const nl_type_10 nl_local_6 = nl_if_value_1_18;
    (void)nl_local_6;
    const nl_type_10 nl_matched_1_22 = nl_local_6;
    uint8_t nl_match_value_1_22;
    switch (nl_matched_1_22.tag) {
    case 2: {
        const uint8_t nl_local_7 = nl_matched_1_22.some;
        (void)nl_local_7;
        nl_match_value_1_22 = nl_local_7;
        break;
    }
    case 1: {
        nl_match_value_1_22 = 79;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_22;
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
    const uint8_t nl_call_10 = nl_fn_10(nl_actual_10_0);
    const uint8_t nl_local_7 = nl_call_10;
    (void)nl_local_7;
    const uint8_t nl_int_16_0 = nl_local_7;
    const uint8_t nl_int_16_1 = 47;
    const _Bool nl_binary_16 = (_Bool)((uintmax_t)nl_int_16_0 == (uintmax_t)nl_int_16_1);
    if (!(nl_binary_16)) {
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
