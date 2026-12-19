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
static nl_type_10 nl_fn_11(const nl_type_10 nl_local_2);
static void nl_fn_10(void);

static nl_type_10 nl_fn_11(const nl_type_10 nl_local_2)
{
    (void)nl_local_2;
    return nl_local_2;
}

static void nl_fn_10(void)
{
    const uint8_t nl_element_3 = 72;
    const uint8_t nl_element_4 = 203;
    const nl_type_10 nl_array_2 = { .elements = { nl_element_3, nl_element_4, } };
    const nl_type_10 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    const nl_type_10 nl_actual_7_0 = nl_local_1;
    const nl_type_10 nl_call_7 = nl_fn_11(nl_actual_7_0);
    const nl_type_10 nl_local_3 = nl_call_7;
    (void)nl_local_3;
    uint8_t nl_loan_result_11;
    {
        const nl_type_10 *const nl_local_4 = &nl_local_3;
        (void)nl_local_4;
        const uint8_t *const nl_span_14 = (nl_local_4)->elements;
        (void)nl_span_14;
        const uint8_t *const nl_local_5 = nl_span_14;
        (void)nl_local_5;
        const size_t nl_local_6 = ((size_t)UINTMAX_C(1));
        (void)nl_local_6;
        const size_t nl_int_23_0 = nl_local_6;
        (void)(nl_local_5);
        const size_t nl_int_23_1 = ((size_t)2);
        const _Bool nl_binary_23 = (_Bool)((uintmax_t)nl_int_23_0 < (uintmax_t)nl_int_23_1);
        uint8_t nl_if_value_2_24;
        if (nl_binary_23) {
            const uint8_t *const nl_span_4 = nl_local_5 + nl_local_6;
            (void)nl_span_4;
            const uint8_t nl_read_5 = *nl_span_4;
            nl_if_value_2_24 = nl_read_5;
        } else {
            nl_if_value_2_24 = 0;
        }
        nl_loan_result_11 = nl_if_value_2_24;
    }
    const uint8_t nl_local_7 = nl_loan_result_11;
    (void)nl_local_7;
    const uint8_t nl_int_29_0 = nl_local_7;
    const uint8_t nl_int_29_1 = 203;
    const _Bool nl_binary_29 = (_Bool)((uintmax_t)nl_int_29_0 == (uintmax_t)nl_int_29_1);
    if (!(nl_binary_29)) {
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
