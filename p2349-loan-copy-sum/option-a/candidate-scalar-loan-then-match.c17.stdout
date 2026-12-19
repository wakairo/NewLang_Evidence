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
typedef struct { uint8_t tag; union { size_t variant_2; uint8_t variant_3; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 16 && _Alignof(nl_type_10) == 8 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_2) == 8 && sizeof(size_t) == 8 && _Alignof(size_t) == 8, "NewLang payload target layout");
_Static_assert(offsetof(nl_type_10, variant_3) == 8 && sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1, "NewLang payload target layout");
typedef struct { uint8_t elements[2]; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 2 && _Alignof(nl_type_11) == 1, "NewLang Array target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_11;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_11;
static size_t nl_fn_11(const nl_type_11 nl_local_2, const nl_type_10 nl_local_3);
static void nl_fn_10(void);

static size_t nl_fn_11(const nl_type_11 nl_local_2, const nl_type_10 nl_local_3)
{
    (void)nl_local_2;
    (void)nl_local_3;
    size_t nl_loan_result_2;
    {
        const nl_type_11 *const nl_local_4 = &nl_local_2;
        (void)nl_local_4;
        const nl_type_11 *const nl_actual_5_0 = nl_local_4;
        const nl_read_span_type_11 nl_span_5 = { nl_actual_5_0->elements, 2 };
        (void)nl_span_5;
        const nl_read_span_type_11 nl_actual_7_0 = nl_span_5;
        const size_t nl_actual_7_1 = ((size_t)UINTMAX_C(1));
        const uint8_t *const nl_span_7 = nl_actual_7_0.data + nl_actual_7_1;
        (void)nl_span_7;
        const uint8_t nl_read_8 = *nl_span_7;
        const uint8_t nl_local_5 = nl_read_8;
        (void)nl_local_5;
        const uint8_t nl_int_13_0 = nl_local_5;
        const uint8_t nl_int_13_1 = 19;
        const _Bool nl_binary_13 = (_Bool)((uintmax_t)nl_int_13_0 == (uintmax_t)nl_int_13_1);
        if (!(nl_binary_13)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        const uint8_t nl_local_6 = 23;
        (void)nl_local_6;
        uint8_t nl_loan_result_19;
        {
            const uint8_t *const nl_local_7 = &nl_local_6;
            (void)nl_local_7;
            const uint8_t nl_read_22 = *nl_local_7;
            nl_loan_result_19 = nl_read_22;
        }
        const uint8_t nl_local_8 = nl_loan_result_19;
        (void)nl_local_8;
        const uint8_t nl_int_27_0 = nl_local_8;
        const uint8_t nl_int_27_1 = 23;
        const _Bool nl_binary_27 = (_Bool)((uintmax_t)nl_int_27_0 == (uintmax_t)nl_int_27_1);
        if (!(nl_binary_27)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        const nl_type_10 nl_matched_2_31 = nl_local_3;
        size_t nl_match_value_2_31;
        switch (nl_matched_2_31.tag) {
        case 1: {
            nl_match_value_2_31 = ((size_t)UINTMAX_C(7));
            break;
        }
        case 2: {
            const size_t nl_local_9 = nl_matched_2_31.variant_2;
            (void)nl_local_9;
            nl_match_value_2_31 = nl_local_9;
            break;
        }
        case 3: {
            const uint8_t nl_local_9 = nl_matched_2_31.variant_3;
            (void)nl_local_9;
            nl_match_value_2_31 = (size_t)nl_local_9;
            break;
        }
        default: abort();
        }
        nl_loan_result_2 = nl_match_value_2_31;
    }
    const size_t nl_local_9 = nl_loan_result_2;
    (void)nl_local_9;
    return nl_local_9;
}

static void nl_fn_10(void)
{
    const uint8_t nl_element_3 = 3;
    const uint8_t nl_element_4 = 19;
    const nl_type_11 nl_array_2 = { .elements = { nl_element_3, nl_element_4, } };
    const nl_type_11 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    const nl_type_11 nl_actual_7_0 = nl_local_1;
    nl_type_10 nl_result_10 = {.tag = 2, .variant_2 = ((size_t)UINTMAX_C(295))};
    const nl_type_10 nl_actual_7_1 = nl_result_10;
    const size_t nl_call_7 = nl_fn_11(nl_actual_7_0, nl_actual_7_1);
    const size_t nl_local_10 = nl_call_7;
    (void)nl_local_10;
    const nl_type_11 nl_actual_13_0 = nl_local_1;
    nl_type_10 nl_result_16 = {.tag = 3, .variant_3 = 61};
    const nl_type_10 nl_actual_13_1 = nl_result_16;
    const size_t nl_call_13 = nl_fn_11(nl_actual_13_0, nl_actual_13_1);
    const size_t nl_local_19 = nl_call_13;
    (void)nl_local_19;
    const nl_type_11 nl_actual_19_0 = nl_local_1;
    nl_type_10 nl_result_21 = {.tag = 1};
    const nl_type_10 nl_actual_19_1 = nl_result_21;
    const size_t nl_call_19 = nl_fn_11(nl_actual_19_0, nl_actual_19_1);
    const size_t nl_local_28 = nl_call_19;
    (void)nl_local_28;
    const _Bool nl_binary_26 = nl_local_10 == ((size_t)UINTMAX_C(295));
    if (!(nl_binary_26)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_31 = nl_local_19 == ((size_t)UINTMAX_C(61));
    if (!(nl_binary_31)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_36 = nl_local_28 == ((size_t)UINTMAX_C(7));
    if (!(nl_binary_36)) {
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
