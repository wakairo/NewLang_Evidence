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
typedef struct { uint8_t elements[2]; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1, "NewLang Array target layout");
static uint8_t nl_fn_11(const nl_type_10 nl_local_2, const size_t nl_local_3);
static void nl_fn_10(void);

static uint8_t nl_fn_11(const nl_type_10 nl_local_2, const size_t nl_local_3)
{
    (void)nl_local_2;
    (void)nl_local_3;
    uint8_t nl_loan_result_2;
    {
        const nl_type_10 *const nl_local_4 = &nl_local_2;
        (void)nl_local_4;
        const uint8_t *const nl_span_5 = (nl_local_4)->elements;
        (void)nl_span_5;
        const uint8_t *const nl_local_5 = nl_span_5;
        (void)nl_local_5;
        const size_t nl_int_11_0 = nl_local_3;
        (void)(nl_local_5);
        const size_t nl_int_11_1 = ((size_t)2);
        const _Bool nl_binary_11 = (_Bool)((uintmax_t)nl_int_11_0 < (uintmax_t)nl_int_11_1);
        uint8_t nl_if_value_2_12;
        if (nl_binary_11) {
            const uint8_t *const nl_span_4 = nl_local_5 + nl_local_3;
            (void)nl_span_4;
            const uint8_t nl_read_5 = *nl_span_4;
            nl_if_value_2_12 = nl_read_5;
        } else {
            nl_if_value_2_12 = 0;
        }
        nl_loan_result_2 = nl_if_value_2_12;
    }
    return nl_loan_result_2;
}

static void nl_fn_10(void)
{
    const uint8_t nl_element_3 = 72;
    const uint8_t nl_element_4 = 203;
    const nl_type_10 nl_array_2 = { .elements = { nl_element_3, nl_element_4, } };
    const nl_type_10 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    const nl_type_10 nl_actual_7_0 = nl_local_1;
    const size_t nl_actual_7_1 = ((size_t)UINTMAX_C(0));
    const uint8_t nl_call_7 = nl_fn_11(nl_actual_7_0, nl_actual_7_1);
    const uint8_t nl_local_6 = nl_call_7;
    (void)nl_local_6;
    const nl_type_10 nl_actual_12_0 = nl_local_1;
    const size_t nl_actual_12_1 = ((size_t)UINTMAX_C(1));
    const uint8_t nl_call_12 = nl_fn_11(nl_actual_12_0, nl_actual_12_1);
    const uint8_t nl_local_11 = nl_call_12;
    (void)nl_local_11;
    const nl_type_10 nl_actual_17_0 = nl_local_1;
    const size_t nl_actual_17_1 = ((size_t)UINTMAX_C(2));
    const uint8_t nl_call_17 = nl_fn_11(nl_actual_17_0, nl_actual_17_1);
    const uint8_t nl_local_16 = nl_call_17;
    (void)nl_local_16;
    const uint8_t nl_int_24_0 = nl_local_6;
    const uint8_t nl_int_24_1 = 72;
    const _Bool nl_binary_24 = (_Bool)((uintmax_t)nl_int_24_0 == (uintmax_t)nl_int_24_1);
    if (!(nl_binary_24)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_29_0 = nl_local_11;
    const uint8_t nl_int_29_1 = 203;
    const _Bool nl_binary_29 = (_Bool)((uintmax_t)nl_int_29_0 == (uintmax_t)nl_int_29_1);
    if (!(nl_binary_29)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_34_0 = nl_local_16;
    const uint8_t nl_int_34_1 = 0;
    const _Bool nl_binary_34 = (_Bool)((uintmax_t)nl_int_34_0 == (uintmax_t)nl_int_34_1);
    if (!(nl_binary_34)) {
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
