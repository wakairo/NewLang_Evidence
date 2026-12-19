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
typedef struct { nl_type_10 elements[2]; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 4 && _Alignof(nl_type_11) == 1, "NewLang Array target layout");
static nl_type_11 nl_fn_11(const nl_type_11 nl_local_4);
static void nl_fn_10(void);

static nl_type_11 nl_fn_11(const nl_type_11 nl_local_4)
{
    (void)nl_local_4;
    return nl_local_4;
}

static void nl_fn_10(void)
{
    const uint8_t nl_element_3 = 72;
    const uint8_t nl_element_4 = 171;
    const nl_type_10 nl_array_2 = { .elements = { nl_element_3, nl_element_4, } };
    const nl_type_10 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    const uint8_t nl_element_8 = 83;
    const uint8_t nl_element_9 = 203;
    const nl_type_10 nl_array_7 = { .elements = { nl_element_8, nl_element_9, } };
    const nl_type_10 nl_local_2 = nl_array_7;
    (void)nl_local_2;
    const nl_type_10 nl_element_13 = nl_local_1;
    const nl_type_10 nl_element_14 = nl_local_2;
    const nl_type_11 nl_array_12 = { .elements = { nl_element_13, nl_element_14, } };
    const nl_type_11 nl_local_3 = nl_array_12;
    (void)nl_local_3;
    const nl_type_11 nl_actual_17_0 = nl_local_3;
    const nl_type_11 nl_call_17 = nl_fn_11(nl_actual_17_0);
    const nl_type_11 nl_local_5 = nl_call_17;
    (void)nl_local_5;
    nl_type_10 nl_loan_result_21;
    {
        const nl_type_11 *const nl_local_6 = &nl_local_5;
        (void)nl_local_6;
        const nl_type_10 *const nl_span_24 = (nl_local_6)->elements;
        (void)nl_span_24;
        const nl_type_10 *const nl_span_26 = nl_span_24 + ((size_t)UINTMAX_C(1));
        (void)nl_span_26;
        const nl_type_10 nl_read_27 = *nl_span_26;
        nl_loan_result_21 = nl_read_27;
    }
    const nl_type_10 nl_local_7 = nl_loan_result_21;
    (void)nl_local_7;
    uint8_t nl_loan_result_30;
    {
        const nl_type_10 *const nl_local_8 = &nl_local_7;
        (void)nl_local_8;
        const uint8_t *const nl_span_33 = (nl_local_8)->elements;
        (void)nl_span_33;
        const uint8_t *const nl_span_35 = nl_span_33 + ((size_t)UINTMAX_C(1));
        (void)nl_span_35;
        const uint8_t nl_read_36 = *nl_span_35;
        nl_loan_result_30 = nl_read_36;
    }
    const uint8_t nl_local_9 = nl_loan_result_30;
    (void)nl_local_9;
    const uint8_t nl_int_41_0 = nl_local_9;
    const uint8_t nl_int_41_1 = 203;
    const _Bool nl_binary_41 = (_Bool)((uintmax_t)nl_int_41_0 == (uintmax_t)nl_int_41_1);
    if (!(nl_binary_41)) {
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
