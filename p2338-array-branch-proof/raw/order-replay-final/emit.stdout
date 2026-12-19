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
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_10;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_10;
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    const uint8_t nl_element_3 = 21;
    const uint8_t nl_element_4 = 93;
    const nl_type_10 nl_array_2 = { .elements = { nl_element_3, nl_element_4, } };
    const nl_type_10 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    size_t nl_local_2 = ((size_t)UINTMAX_C(0));
    (void)nl_local_2;
    uint8_t nl_loan_result_10;
    {
        const nl_type_10 *const nl_local_3 = &nl_local_1;
        (void)nl_local_3;
        const nl_type_10 *const nl_actual_13_0 = nl_local_3;
        const nl_read_span_type_10 nl_span_13 = { nl_actual_13_0->elements, 2 };
        (void)nl_span_13;
        const nl_read_span_type_10 nl_local_4 = nl_span_13;
        (void)nl_local_4;
        const nl_read_span_type_10 nl_actual_26_0 = nl_local_4;
        const size_t nl_actual_26_1 = nl_local_2;
        size_t nl_block_result_18;
        {
            {
                size_t *const nl_local_5 = &nl_local_2;
                (void)nl_local_5;
                const size_t nl_incoming_21 = ((size_t)UINTMAX_C(1));
                *nl_local_5 = nl_incoming_21;
            }
            nl_block_result_18 = ((size_t)UINTMAX_C(1));
        }
        const size_t nl_actual_26_2 = nl_block_result_18;
        const nl_read_span_type_10 nl_span_26 = { nl_actual_26_2 ? nl_actual_26_0.data + nl_actual_26_1 : NULL, nl_actual_26_2 };
        (void)nl_span_26;
        const nl_read_span_type_10 nl_local_6 = nl_span_26;
        (void)nl_local_6;
        const nl_read_span_type_10 nl_actual_31_0 = nl_local_6;
        const size_t nl_actual_31_1 = ((size_t)UINTMAX_C(0));
        const uint8_t *const nl_span_31 = nl_actual_31_0.data + nl_actual_31_1;
        (void)nl_span_31;
        const uint8_t nl_read_32 = *nl_span_31;
        nl_loan_result_10 = nl_read_32;
    }
    const uint8_t nl_local_7 = nl_loan_result_10;
    (void)nl_local_7;
    const uint8_t nl_int_37_0 = nl_local_7;
    const uint8_t nl_int_37_1 = 21;
    const _Bool nl_binary_37 = (_Bool)((uintmax_t)nl_int_37_0 == (uintmax_t)nl_int_37_1);
    if (!(nl_binary_37)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_42 = nl_local_2 == ((size_t)UINTMAX_C(1));
    if (!(nl_binary_42)) {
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
