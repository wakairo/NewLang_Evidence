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
static uint8_t nl_fn_11(const nl_type_10 *const nl_local_3);
static uint8_t nl_fn_12(nl_type_10 *const nl_local_6, const uint8_t nl_local_7);
static void nl_fn_10(void);

static uint8_t nl_fn_11(const nl_type_10 *const nl_local_3)
{
    (void)nl_local_3;
    const nl_type_10 *const nl_actual_3_0 = nl_local_3;
    const nl_read_span_type_10 nl_span_3 = { nl_actual_3_0->elements, 3 };
    (void)nl_span_3;
    const nl_read_span_type_10 nl_actual_5_0 = nl_span_3;
    const size_t nl_actual_5_1 = ((size_t)UINTMAX_C(1));
    const uint8_t *const nl_span_5 = nl_actual_5_0.data + nl_actual_5_1;
    (void)nl_span_5;
    const uint8_t nl_read_6 = *nl_span_5;
    return nl_read_6;
}

static uint8_t nl_fn_12(nl_type_10 *const nl_local_6, const uint8_t nl_local_7)
{
    (void)nl_local_6;
    (void)nl_local_7;
    nl_type_10 *const nl_actual_4_0 = nl_local_6;
    const nl_write_span_type_10 nl_span_4 = { nl_actual_4_0->elements, 3 };
    (void)nl_span_4;
    const nl_write_span_type_10 nl_actual_6_0 = nl_span_4;
    const size_t nl_actual_6_1 = ((size_t)UINTMAX_C(1));
    uint8_t *const nl_span_6 = nl_actual_6_0.data + nl_actual_6_1;
    (void)nl_span_6;
    const uint8_t nl_incoming_2 = nl_local_7;
    const uint8_t nl_replace_old_2 = *nl_span_6;
    *nl_span_6 = nl_incoming_2;
    return nl_replace_old_2;
}

static void nl_fn_10(void)
{
    const uint8_t nl_element_3 = 71;
    const uint8_t nl_element_4 = 23;
    const uint8_t nl_element_5 = 83;
    const nl_type_10 nl_array_2 = { .elements = { nl_element_3, nl_element_4, nl_element_5, } };
    nl_type_10 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    uint8_t nl_loan_result_8;
    {
        const nl_type_10 *const nl_local_2 = &nl_local_1;
        (void)nl_local_2;
        const nl_type_10 *const nl_actual_10_0 = nl_local_2;
        const uint8_t nl_call_10 = nl_fn_11(nl_actual_10_0);
        nl_loan_result_8 = nl_call_10;
    }
    const uint8_t nl_local_4 = nl_loan_result_8;
    (void)nl_local_4;
    uint8_t nl_loan_result_14;
    {
        nl_type_10 *const nl_local_5 = &nl_local_1;
        (void)nl_local_5;
        nl_type_10 *const nl_actual_16_0 = nl_local_5;
        const uint8_t nl_actual_16_1 = 41;
        const uint8_t nl_call_16 = nl_fn_12(nl_actual_16_0, nl_actual_16_1);
        nl_loan_result_14 = nl_call_16;
    }
    const uint8_t nl_local_8 = nl_loan_result_14;
    (void)nl_local_8;
    uint8_t nl_loan_result_21;
    {
        const nl_type_10 *const nl_local_9 = &nl_local_1;
        (void)nl_local_9;
        const nl_type_10 *const nl_actual_23_0 = nl_local_9;
        const uint8_t nl_call_23 = nl_fn_11(nl_actual_23_0);
        nl_loan_result_21 = nl_call_23;
    }
    const uint8_t nl_local_11 = nl_loan_result_21;
    (void)nl_local_11;
    uint8_t nl_loan_result_27;
    {
        const nl_type_10 *const nl_local_12 = &nl_local_1;
        (void)nl_local_12;
        const nl_type_10 *const nl_actual_30_0 = nl_local_12;
        const nl_read_span_type_10 nl_span_30 = { nl_actual_30_0->elements, 3 };
        (void)nl_span_30;
        const nl_read_span_type_10 nl_actual_32_0 = nl_span_30;
        const size_t nl_actual_32_1 = ((size_t)UINTMAX_C(0));
        const uint8_t *const nl_span_32 = nl_actual_32_0.data + nl_actual_32_1;
        (void)nl_span_32;
        const uint8_t nl_read_33 = *nl_span_32;
        nl_loan_result_27 = nl_read_33;
    }
    const uint8_t nl_local_13 = nl_loan_result_27;
    (void)nl_local_13;
    uint8_t nl_loan_result_36;
    {
        const nl_type_10 *const nl_local_14 = &nl_local_1;
        (void)nl_local_14;
        const nl_type_10 *const nl_actual_39_0 = nl_local_14;
        const nl_read_span_type_10 nl_span_39 = { nl_actual_39_0->elements, 3 };
        (void)nl_span_39;
        const nl_read_span_type_10 nl_actual_41_0 = nl_span_39;
        const size_t nl_actual_41_1 = ((size_t)UINTMAX_C(2));
        const uint8_t *const nl_span_41 = nl_actual_41_0.data + nl_actual_41_1;
        (void)nl_span_41;
        const uint8_t nl_read_42 = *nl_span_41;
        nl_loan_result_36 = nl_read_42;
    }
    const uint8_t nl_local_15 = nl_loan_result_36;
    (void)nl_local_15;
    const uint8_t nl_int_47_0 = nl_local_4;
    const uint8_t nl_int_47_1 = 23;
    const _Bool nl_binary_47 = (_Bool)((uintmax_t)nl_int_47_0 == (uintmax_t)nl_int_47_1);
    if (!(nl_binary_47)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_52_0 = nl_local_8;
    const uint8_t nl_int_52_1 = 23;
    const _Bool nl_binary_52 = (_Bool)((uintmax_t)nl_int_52_0 == (uintmax_t)nl_int_52_1);
    if (!(nl_binary_52)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_57_0 = nl_local_11;
    const uint8_t nl_int_57_1 = 41;
    const _Bool nl_binary_57 = (_Bool)((uintmax_t)nl_int_57_0 == (uintmax_t)nl_int_57_1);
    if (!(nl_binary_57)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_62_0 = nl_local_13;
    const uint8_t nl_int_62_1 = 71;
    const _Bool nl_binary_62 = (_Bool)((uintmax_t)nl_int_62_0 == (uintmax_t)nl_int_62_1);
    if (!(nl_binary_62)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_67_0 = nl_local_15;
    const uint8_t nl_int_67_1 = 83;
    const _Bool nl_binary_67 = (_Bool)((uintmax_t)nl_int_67_0 == (uintmax_t)nl_int_67_1);
    if (!(nl_binary_67)) {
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
