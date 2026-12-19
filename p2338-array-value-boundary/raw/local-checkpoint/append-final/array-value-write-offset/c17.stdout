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
typedef struct { size_t elements[3]; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 24 && _Alignof(nl_type_10) == 8, "NewLang Array target layout");
typedef struct { const size_t *data; size_t length; } nl_read_span_type_10;
typedef struct { size_t *data; size_t length; } nl_write_span_type_10;
static nl_type_10 nl_fn_10(const nl_type_10 nl_local_2, const size_t nl_local_3, const size_t nl_local_4);
static size_t nl_fn_12(const nl_type_10 nl_local_18, const size_t nl_local_19);
static void nl_fn_11(void);

static nl_type_10 nl_fn_10(const nl_type_10 nl_local_2, const size_t nl_local_3, const size_t nl_local_4)
{
    (void)nl_local_2;
    (void)nl_local_3;
    (void)nl_local_4;
    nl_type_10 nl_local_5 = nl_local_2;
    (void)nl_local_5;
    {
        nl_type_10 *const nl_local_6 = &nl_local_5;
        (void)nl_local_6;
        nl_type_10 *const nl_actual_8_0 = nl_local_6;
        const nl_write_span_type_10 nl_span_8 = { nl_actual_8_0->elements, 3 };
        (void)nl_span_8;
        const nl_write_span_type_10 nl_local_7 = nl_span_8;
        (void)nl_local_7;
        const nl_write_span_type_10 nl_actual_13_0 = nl_local_7;
        const size_t nl_actual_13_1 = ((size_t)UINTMAX_C(1));
        size_t *const nl_span_13 = nl_actual_13_0.data + nl_actual_13_1;
        (void)nl_span_13;
        const size_t nl_read_14 = *nl_span_13;
        const size_t nl_local_8 = nl_read_14;
        (void)nl_local_8;
        const size_t nl_int_20_0 = nl_local_8;
        const nl_write_span_type_10 nl_actual_19_0 = nl_local_7;
        const size_t nl_span_length_19 = nl_actual_19_0.length;
        const size_t nl_int_20_1 = nl_span_length_19;
        const _Bool nl_binary_20 = (_Bool)((uintmax_t)nl_int_20_0 < (uintmax_t)nl_int_20_1);
        if (nl_binary_20) {
            const size_t nl_binary_4 = nl_local_8 + ((size_t)UINTMAX_C(1));
            const size_t nl_local_9 = nl_binary_4;
            (void)nl_local_9;
            const _Bool nl_binary_9 = nl_local_8 == nl_local_3;
            _Bool nl_if_value_3_10;
            if (nl_binary_9) {
                const _Bool nl_binary_4 = nl_local_8 < ((size_t)UINTMAX_C(1));
                _Bool nl_if_value_4_5;
                if (nl_binary_4) {
                    const size_t nl_int_5_0 = nl_local_9;
                    const nl_write_span_type_10 nl_actual_4_0 = nl_local_7;
                    const size_t nl_span_length_4 = nl_actual_4_0.length;
                    const size_t nl_int_5_1 = nl_span_length_4;
                    const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
                    nl_if_value_4_5 = nl_binary_5;
                } else {
                    nl_if_value_4_5 = 0;
                }
                nl_if_value_3_10 = nl_if_value_4_5;
            } else {
                nl_if_value_3_10 = 0;
            }
            if (nl_if_value_3_10) {
                const nl_write_span_type_10 nl_actual_5_0 = nl_local_7;
                const size_t nl_actual_5_1 = nl_local_9;
                size_t *const nl_span_5 = nl_actual_5_0.data + nl_actual_5_1;
                (void)nl_span_5;
                const size_t nl_incoming_2 = nl_local_4;
                const size_t nl_replace_old_2 = *nl_span_5;
                *nl_span_5 = nl_incoming_2;
                (void)nl_replace_old_2;
            } else {
            }
        } else {
        }
    }
    return nl_local_5;
}

static size_t nl_fn_12(const nl_type_10 nl_local_18, const size_t nl_local_19)
{
    (void)nl_local_18;
    (void)nl_local_19;
    size_t nl_loan_result_2;
    {
        const nl_type_10 *const nl_local_20 = &nl_local_18;
        (void)nl_local_20;
        const nl_type_10 *const nl_actual_5_0 = nl_local_20;
        const nl_read_span_type_10 nl_span_5 = { nl_actual_5_0->elements, 3 };
        (void)nl_span_5;
        const nl_read_span_type_10 nl_local_21 = nl_span_5;
        (void)nl_local_21;
        const size_t nl_int_11_0 = nl_local_19;
        const nl_read_span_type_10 nl_actual_10_0 = nl_local_21;
        const size_t nl_span_length_10 = nl_actual_10_0.length;
        const size_t nl_int_11_1 = nl_span_length_10;
        const _Bool nl_binary_11 = (_Bool)((uintmax_t)nl_int_11_0 < (uintmax_t)nl_int_11_1);
        size_t nl_if_value_2_12;
        if (nl_binary_11) {
            const nl_read_span_type_10 nl_actual_4_0 = nl_local_21;
            const size_t nl_actual_4_1 = nl_local_19;
            const size_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
            (void)nl_span_4;
            const size_t nl_read_5 = *nl_span_4;
            nl_if_value_2_12 = nl_read_5;
        } else {
            nl_if_value_2_12 = ((size_t)UINTMAX_C(0));
        }
        nl_loan_result_2 = nl_if_value_2_12;
    }
    return nl_loan_result_2;
}

static void nl_fn_11(void)
{
    const size_t nl_element_3 = ((size_t)UINTMAX_C(29));
    const size_t nl_element_4 = ((size_t)UINTMAX_C(0));
    const size_t nl_element_5 = ((size_t)UINTMAX_C(83));
    const nl_type_10 nl_array_2 = { .elements = { nl_element_3, nl_element_4, nl_element_5, } };
    const nl_type_10 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    const nl_type_10 nl_actual_8_0 = nl_local_1;
    const size_t nl_actual_8_1 = ((size_t)UINTMAX_C(0));
    const size_t nl_actual_8_2 = ((size_t)UINTMAX_C(2));
    const nl_type_10 nl_call_8 = nl_fn_10(nl_actual_8_0, nl_actual_8_1, nl_actual_8_2);
    const nl_type_10 nl_local_9 = nl_call_8;
    (void)nl_local_9;
    const nl_type_10 nl_actual_14_0 = nl_local_9;
    const size_t nl_actual_14_1 = ((size_t)UINTMAX_C(2));
    const size_t nl_actual_14_2 = ((size_t)UINTMAX_C(103));
    const nl_type_10 nl_call_14 = nl_fn_10(nl_actual_14_0, nl_actual_14_1, nl_actual_14_2);
    const nl_type_10 nl_local_17 = nl_call_14;
    (void)nl_local_17;
    const nl_type_10 nl_actual_20_0 = nl_local_1;
    const size_t nl_actual_20_1 = ((size_t)UINTMAX_C(1));
    const size_t nl_call_20 = nl_fn_12(nl_actual_20_0, nl_actual_20_1);
    const size_t nl_local_22 = nl_call_20;
    (void)nl_local_22;
    const nl_type_10 nl_actual_25_0 = nl_local_9;
    const size_t nl_actual_25_1 = ((size_t)UINTMAX_C(1));
    const size_t nl_call_25 = nl_fn_12(nl_actual_25_0, nl_actual_25_1);
    const size_t nl_local_27 = nl_call_25;
    (void)nl_local_27;
    const nl_type_10 nl_actual_30_0 = nl_local_17;
    const size_t nl_actual_30_1 = ((size_t)UINTMAX_C(1));
    const size_t nl_call_30 = nl_fn_12(nl_actual_30_0, nl_actual_30_1);
    const size_t nl_local_32 = nl_call_30;
    (void)nl_local_32;
    const nl_type_10 nl_actual_35_0 = nl_local_17;
    const size_t nl_actual_35_1 = ((size_t)UINTMAX_C(0));
    const size_t nl_call_35 = nl_fn_12(nl_actual_35_0, nl_actual_35_1);
    const size_t nl_local_37 = nl_call_35;
    (void)nl_local_37;
    const nl_type_10 nl_actual_40_0 = nl_local_17;
    const size_t nl_actual_40_1 = ((size_t)UINTMAX_C(2));
    const size_t nl_call_40 = nl_fn_12(nl_actual_40_0, nl_actual_40_1);
    const size_t nl_local_42 = nl_call_40;
    (void)nl_local_42;
    const _Bool nl_binary_47 = nl_local_22 == ((size_t)UINTMAX_C(0));
    if (!(nl_binary_47)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_52 = nl_local_27 == ((size_t)UINTMAX_C(2));
    if (!(nl_binary_52)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_57 = nl_local_32 == ((size_t)UINTMAX_C(2));
    if (!(nl_binary_57)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_62 = nl_local_37 == ((size_t)UINTMAX_C(29));
    if (!(nl_binary_62)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_67 = nl_local_42 == ((size_t)UINTMAX_C(83));
    if (!(nl_binary_67)) {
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
