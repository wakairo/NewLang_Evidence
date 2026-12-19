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
typedef struct { uint8_t elements[3]; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 3 && _Alignof(nl_type_10) == 1, "NewLang Array target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_10;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_10;
static nl_type_10 nl_fn_10(const nl_type_10 nl_local_2, const size_t nl_local_3, const size_t nl_local_4, const uint8_t nl_local_5);
static uint8_t nl_fn_12(const nl_type_10 nl_local_11, const size_t nl_local_12);
static void nl_fn_11(void);

static nl_type_10 nl_fn_10(const nl_type_10 nl_local_2, const size_t nl_local_3, const size_t nl_local_4, const uint8_t nl_local_5)
{
    (void)nl_local_2;
    (void)nl_local_3;
    (void)nl_local_4;
    (void)nl_local_5;
    nl_type_10 nl_local_6 = nl_local_2;
    (void)nl_local_6;
    {
        nl_type_10 *const nl_local_7 = &nl_local_6;
        (void)nl_local_7;
        nl_type_10 *const nl_actual_8_0 = nl_local_7;
        const nl_write_span_type_10 nl_span_8 = { nl_actual_8_0->elements, 3 };
        (void)nl_span_8;
        const nl_write_span_type_10 nl_actual_11_0 = nl_span_8;
        const size_t nl_actual_11_1 = ((size_t)UINTMAX_C(1));
        const size_t nl_actual_11_2 = ((size_t)UINTMAX_C(2));
        const nl_write_span_type_10 nl_span_11 = { nl_actual_11_2 ? nl_actual_11_0.data + nl_actual_11_1 : NULL, nl_actual_11_2 };
        (void)nl_span_11;
        const nl_write_span_type_10 nl_local_8 = nl_span_11;
        (void)nl_local_8;
        const nl_write_span_type_10 nl_actual_17_0 = nl_local_8;
        const size_t nl_actual_17_1 = ((size_t)UINTMAX_C(0));
        const size_t nl_actual_17_2 = ((size_t)UINTMAX_C(1));
        const nl_write_span_type_10 nl_span_17 = { nl_actual_17_2 ? nl_actual_17_0.data + nl_actual_17_1 : NULL, nl_actual_17_2 };
        (void)nl_span_17;
        const nl_write_span_type_10 nl_local_9 = nl_span_17;
        (void)nl_local_9;
        const _Bool nl_binary_22 = nl_local_3 == nl_local_4;
        _Bool nl_if_value_2_23;
        if (nl_binary_22) {
            const size_t nl_int_5_0 = nl_local_3;
            const nl_write_span_type_10 nl_actual_4_0 = nl_local_9;
            const size_t nl_span_length_4 = nl_actual_4_0.length;
            const size_t nl_int_5_1 = nl_span_length_4;
            const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
            _Bool nl_if_value_3_6;
            if (nl_binary_5) {
                const _Bool nl_binary_4 = nl_local_3 < ((size_t)UINTMAX_C(2));
                nl_if_value_3_6 = nl_binary_4;
            } else {
                nl_if_value_3_6 = 0;
            }
            nl_if_value_2_23 = nl_if_value_3_6;
        } else {
            nl_if_value_2_23 = 0;
        }
        if (nl_if_value_2_23) {
            const nl_write_span_type_10 nl_actual_5_0 = nl_local_8;
            const size_t nl_actual_5_1 = nl_local_3;
            uint8_t *const nl_span_5 = nl_actual_5_0.data + nl_actual_5_1;
            (void)nl_span_5;
            const uint8_t nl_incoming_2 = nl_local_5;
            const uint8_t nl_replace_old_2 = *nl_span_5;
            *nl_span_5 = nl_incoming_2;
            (void)nl_replace_old_2;
        } else {
        }
    }
    return nl_local_6;
}

static uint8_t nl_fn_12(const nl_type_10 nl_local_11, const size_t nl_local_12)
{
    (void)nl_local_11;
    (void)nl_local_12;
    uint8_t nl_loan_result_2;
    {
        const nl_type_10 *const nl_local_13 = &nl_local_11;
        (void)nl_local_13;
        const nl_type_10 *const nl_actual_5_0 = nl_local_13;
        const nl_read_span_type_10 nl_span_5 = { nl_actual_5_0->elements, 3 };
        (void)nl_span_5;
        const nl_read_span_type_10 nl_local_14 = nl_span_5;
        (void)nl_local_14;
        const size_t nl_int_11_0 = nl_local_12;
        const nl_read_span_type_10 nl_actual_10_0 = nl_local_14;
        const size_t nl_span_length_10 = nl_actual_10_0.length;
        const size_t nl_int_11_1 = nl_span_length_10;
        const _Bool nl_binary_11 = (_Bool)((uintmax_t)nl_int_11_0 < (uintmax_t)nl_int_11_1);
        uint8_t nl_if_value_2_12;
        if (nl_binary_11) {
            const nl_read_span_type_10 nl_actual_4_0 = nl_local_14;
            const size_t nl_actual_4_1 = nl_local_12;
            const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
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

static void nl_fn_11(void)
{
    const uint8_t nl_element_3 = 29;
    const uint8_t nl_element_4 = 57;
    const uint8_t nl_element_5 = 83;
    const nl_type_10 nl_array_2 = { .elements = { nl_element_3, nl_element_4, nl_element_5, } };
    const nl_type_10 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    const nl_type_10 nl_actual_8_0 = nl_local_1;
    const size_t nl_actual_8_1 = ((size_t)UINTMAX_C(0));
    const size_t nl_actual_8_2 = ((size_t)UINTMAX_C(0));
    const uint8_t nl_actual_8_3 = 71;
    const nl_type_10 nl_call_8 = nl_fn_10(nl_actual_8_0, nl_actual_8_1, nl_actual_8_2, nl_actual_8_3);
    const nl_type_10 nl_local_10 = nl_call_8;
    (void)nl_local_10;
    const nl_type_10 nl_actual_15_0 = nl_local_1;
    const size_t nl_actual_15_1 = ((size_t)UINTMAX_C(1));
    const uint8_t nl_call_15 = nl_fn_12(nl_actual_15_0, nl_actual_15_1);
    const uint8_t nl_local_15 = nl_call_15;
    (void)nl_local_15;
    const nl_type_10 nl_actual_20_0 = nl_local_10;
    const size_t nl_actual_20_1 = ((size_t)UINTMAX_C(1));
    const uint8_t nl_call_20 = nl_fn_12(nl_actual_20_0, nl_actual_20_1);
    const uint8_t nl_local_20 = nl_call_20;
    (void)nl_local_20;
    const uint8_t nl_int_27_0 = nl_local_15;
    const uint8_t nl_int_27_1 = 57;
    const _Bool nl_binary_27 = (_Bool)((uintmax_t)nl_int_27_0 == (uintmax_t)nl_int_27_1);
    if (!(nl_binary_27)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_32_0 = nl_local_20;
    const uint8_t nl_int_32_1 = 71;
    const _Bool nl_binary_32 = (_Bool)((uintmax_t)nl_int_32_0 == (uintmax_t)nl_int_32_1);
    if (!(nl_binary_32)) {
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
