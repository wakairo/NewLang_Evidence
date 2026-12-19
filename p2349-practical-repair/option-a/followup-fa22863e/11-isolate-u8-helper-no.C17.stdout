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
typedef struct { uint8_t elements[2]; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1, "NewLang Array target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_10;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_10;
static uint8_t nl_fn_11(const nl_type_10 nl_local_2);
static void nl_fn_12(void);

static uint8_t nl_fn_11(const nl_type_10 nl_local_2)
{
    (void)nl_local_2;
    uint8_t nl_loan_result_2;
    {
        const nl_type_10 *const nl_local_3 = &nl_local_2;
        (void)nl_local_3;
        const nl_type_10 *const nl_actual_5_0 = nl_local_3;
        const nl_read_span_type_10 nl_span_5 = { nl_actual_5_0->elements, 2 };
        (void)nl_span_5;
        const nl_read_span_type_10 nl_local_4 = nl_span_5;
        (void)nl_local_4;
        const nl_read_span_type_10 nl_actual_10_0 = nl_local_4;
        const size_t nl_actual_10_1 = ((size_t)UINTMAX_C(1));
        const uint8_t *const nl_span_10 = nl_actual_10_0.data + nl_actual_10_1;
        (void)nl_span_10;
        const uint8_t nl_read_11 = *nl_span_10;
        nl_loan_result_2 = nl_read_11;
    }
    const uint8_t nl_local_5 = nl_loan_result_2;
    (void)nl_local_5;
    nl_type_11 nl_result_15 = {.tag = 2, .some = nl_local_5};
    const nl_type_11 nl_local_6 = nl_result_15;
    (void)nl_local_6;
    const nl_type_11 nl_matched_1_19 = nl_local_6;
    uint8_t nl_match_value_1_19;
    switch (nl_matched_1_19.tag) {
    case 2: {
        const uint8_t nl_local_7 = nl_matched_1_19.some;
        (void)nl_local_7;
        nl_match_value_1_19 = nl_local_7;
        break;
    }
    case 1: {
        nl_match_value_1_19 = 79;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_19;
}

static void nl_fn_12(void)
{
    const uint8_t nl_element_3 = 2;
    const uint8_t nl_element_4 = 47;
    const nl_type_10 nl_array_2 = { .elements = { nl_element_3, nl_element_4, } };
    const nl_type_10 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    const nl_type_10 nl_actual_7_0 = nl_local_1;
    const uint8_t nl_call_7 = nl_fn_11(nl_actual_7_0);
    const uint8_t nl_local_7 = nl_call_7;
    (void)nl_local_7;
    const uint8_t nl_int_13_0 = nl_local_7;
    const uint8_t nl_int_13_1 = 47;
    const _Bool nl_binary_13 = (_Bool)((uintmax_t)nl_int_13_0 == (uintmax_t)nl_int_13_1);
    if (!(nl_binary_13)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_12();
    return 0;
}
