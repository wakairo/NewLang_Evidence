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
typedef struct { uint8_t f0; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 1 && _Alignof(nl_type_12) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { nl_type_12 variant_1; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_1) == 1 && sizeof(nl_type_12) == 1 && _Alignof(nl_type_12) == 1, "NewLang payload target layout");
typedef struct { uint8_t elements[2]; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 2 && _Alignof(nl_type_11) == 1, "NewLang Array target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_11;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_11;
static nl_type_10 nl_fn_11(const uint8_t nl_local_4);
static uint8_t nl_fn_12(const nl_type_11 nl_local_1);
static void nl_fn_10(void);

static nl_type_10 nl_fn_11(const uint8_t nl_local_4)
{
    (void)nl_local_4;
    const uint8_t nl_int_4_0 = nl_local_4;
    const uint8_t nl_int_4_1 = 0;
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
    nl_type_10 nl_if_value_1_5;
    if (nl_binary_4) {
        nl_type_10 nl_result_2 = {.tag = 2};
        nl_if_value_1_5 = nl_result_2;
    } else {
        const uint8_t nl_member_4 = nl_local_4;
        const nl_type_12 nl_product_2 = { .f0 = nl_member_4, };
        nl_type_10 nl_result_5 = {.tag = 1, .variant_1 = nl_product_2};
        nl_if_value_1_5 = nl_result_5;
    }
    return nl_if_value_1_5;
}

static uint8_t nl_fn_12(const nl_type_11 nl_local_1)
{
    (void)nl_local_1;
    uint8_t nl_loan_result_2;
    {
        const nl_type_11 *const nl_local_2 = &nl_local_1;
        (void)nl_local_2;
        const nl_type_11 *const nl_actual_5_0 = nl_local_2;
        const nl_read_span_type_11 nl_span_5 = { nl_actual_5_0->elements, 2 };
        (void)nl_span_5;
        const nl_read_span_type_11 nl_actual_7_0 = nl_span_5;
        const size_t nl_actual_7_1 = ((size_t)UINTMAX_C(1));
        const uint8_t *const nl_span_7 = nl_actual_7_0.data + nl_actual_7_1;
        (void)nl_span_7;
        const uint8_t nl_read_8 = *nl_span_7;
        const uint8_t nl_local_3 = nl_read_8;
        (void)nl_local_3;
        const uint8_t nl_actual_11_0 = nl_local_3;
        const nl_type_10 nl_call_11 = nl_fn_11(nl_actual_11_0);
        const nl_type_10 nl_matched_2_13 = nl_call_11;
        uint8_t nl_match_value_2_13;
        switch (nl_matched_2_13.tag) {
        case 1: {
            const nl_type_12 nl_local_5 = nl_matched_2_13.variant_1;
            (void)nl_local_5;
            nl_match_value_2_13 = nl_local_5.f0;
            break;
        }
        case 2: {
            nl_match_value_2_13 = 41;
            break;
        }
        default: abort();
        }
        nl_loan_result_2 = nl_match_value_2_13;
    }
    return nl_loan_result_2;
}

static void nl_fn_10(void)
{
    const uint8_t nl_element_4 = 99;
    const uint8_t nl_element_5 = 173;
    const nl_type_11 nl_array_3 = { .elements = { nl_element_4, nl_element_5, } };
    const nl_type_11 nl_actual_2_0 = nl_array_3;
    const uint8_t nl_call_2 = nl_fn_12(nl_actual_2_0);
    const uint8_t nl_local_5 = nl_call_2;
    (void)nl_local_5;
    const uint8_t nl_element_10 = 99;
    const uint8_t nl_element_11 = 0;
    const nl_type_11 nl_array_9 = { .elements = { nl_element_10, nl_element_11, } };
    const nl_type_11 nl_actual_8_0 = nl_array_9;
    const uint8_t nl_call_8 = nl_fn_12(nl_actual_8_0);
    const uint8_t nl_local_10 = nl_call_8;
    (void)nl_local_10;
    const uint8_t nl_int_16_0 = nl_local_5;
    const uint8_t nl_int_16_1 = 173;
    const _Bool nl_binary_16 = (_Bool)((uintmax_t)nl_int_16_0 == (uintmax_t)nl_int_16_1);
    if (!(nl_binary_16)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_21_0 = nl_local_10;
    const uint8_t nl_int_21_1 = 41;
    const _Bool nl_binary_21 = (_Bool)((uintmax_t)nl_int_21_0 == (uintmax_t)nl_int_21_1);
    if (!(nl_binary_21)) {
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
