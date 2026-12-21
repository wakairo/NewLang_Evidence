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
static void nl_fn_10(void);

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
        const nl_type_10 *const nl_actual_11_0 = nl_local_2;
        const nl_read_span_type_10 nl_span_11 = { nl_actual_11_0->elements, 3 };
        (void)nl_span_11;
        const nl_read_span_type_10 nl_actual_13_0 = nl_span_11;
        const size_t nl_actual_13_1 = ((size_t)UINTMAX_C(1));
        const uint8_t *const nl_span_13 = nl_actual_13_0.data + nl_actual_13_1;
        (void)nl_span_13;
        const uint8_t nl_read_14 = *nl_span_13;
        nl_loan_result_8 = nl_read_14;
    }
    const uint8_t nl_local_3 = nl_loan_result_8;
    (void)nl_local_3;
    uint8_t nl_loan_result_17;
    {
        nl_type_10 *const nl_local_4 = &nl_local_1;
        (void)nl_local_4;
        nl_type_10 *const nl_actual_21_0 = nl_local_4;
        const nl_write_span_type_10 nl_span_21 = { nl_actual_21_0->elements, 3 };
        (void)nl_span_21;
        const nl_write_span_type_10 nl_actual_23_0 = nl_span_21;
        const size_t nl_actual_23_1 = ((size_t)UINTMAX_C(1));
        uint8_t *const nl_span_23 = nl_actual_23_0.data + nl_actual_23_1;
        (void)nl_span_23;
        const uint8_t nl_incoming_19 = 41;
        const uint8_t nl_replace_old_19 = *nl_span_23;
        *nl_span_23 = nl_incoming_19;
        nl_loan_result_17 = nl_replace_old_19;
    }
    const uint8_t nl_local_5 = nl_loan_result_17;
    (void)nl_local_5;
    uint8_t nl_loan_result_27;
    {
        const nl_type_10 *const nl_local_6 = &nl_local_1;
        (void)nl_local_6;
        const nl_type_10 *const nl_actual_30_0 = nl_local_6;
        const nl_read_span_type_10 nl_span_30 = { nl_actual_30_0->elements, 3 };
        (void)nl_span_30;
        const nl_read_span_type_10 nl_actual_32_0 = nl_span_30;
        const size_t nl_actual_32_1 = ((size_t)UINTMAX_C(1));
        const uint8_t *const nl_span_32 = nl_actual_32_0.data + nl_actual_32_1;
        (void)nl_span_32;
        const uint8_t nl_read_33 = *nl_span_32;
        nl_loan_result_27 = nl_read_33;
    }
    const uint8_t nl_local_7 = nl_loan_result_27;
    (void)nl_local_7;
    uint8_t nl_loan_result_36;
    {
        const nl_type_10 *const nl_local_8 = &nl_local_1;
        (void)nl_local_8;
        const nl_type_10 *const nl_actual_39_0 = nl_local_8;
        const nl_read_span_type_10 nl_span_39 = { nl_actual_39_0->elements, 3 };
        (void)nl_span_39;
        const nl_read_span_type_10 nl_actual_41_0 = nl_span_39;
        const size_t nl_actual_41_1 = ((size_t)UINTMAX_C(0));
        const uint8_t *const nl_span_41 = nl_actual_41_0.data + nl_actual_41_1;
        (void)nl_span_41;
        const uint8_t nl_read_42 = *nl_span_41;
        nl_loan_result_36 = nl_read_42;
    }
    const uint8_t nl_local_9 = nl_loan_result_36;
    (void)nl_local_9;
    uint8_t nl_loan_result_45;
    {
        const nl_type_10 *const nl_local_10 = &nl_local_1;
        (void)nl_local_10;
        const nl_type_10 *const nl_actual_48_0 = nl_local_10;
        const nl_read_span_type_10 nl_span_48 = { nl_actual_48_0->elements, 3 };
        (void)nl_span_48;
        const nl_read_span_type_10 nl_actual_50_0 = nl_span_48;
        const size_t nl_actual_50_1 = ((size_t)UINTMAX_C(2));
        const uint8_t *const nl_span_50 = nl_actual_50_0.data + nl_actual_50_1;
        (void)nl_span_50;
        const uint8_t nl_read_51 = *nl_span_50;
        nl_loan_result_45 = nl_read_51;
    }
    const uint8_t nl_local_11 = nl_loan_result_45;
    (void)nl_local_11;
    const uint8_t nl_int_56_0 = nl_local_3;
    const uint8_t nl_int_56_1 = 23;
    const _Bool nl_binary_56 = (_Bool)((uintmax_t)nl_int_56_0 == (uintmax_t)nl_int_56_1);
    if (!(nl_binary_56)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_61_0 = nl_local_5;
    const uint8_t nl_int_61_1 = 23;
    const _Bool nl_binary_61 = (_Bool)((uintmax_t)nl_int_61_0 == (uintmax_t)nl_int_61_1);
    if (!(nl_binary_61)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_66_0 = nl_local_7;
    const uint8_t nl_int_66_1 = 41;
    const _Bool nl_binary_66 = (_Bool)((uintmax_t)nl_int_66_0 == (uintmax_t)nl_int_66_1);
    if (!(nl_binary_66)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_71_0 = nl_local_9;
    const uint8_t nl_int_71_1 = 71;
    const _Bool nl_binary_71 = (_Bool)((uintmax_t)nl_int_71_0 == (uintmax_t)nl_int_71_1);
    if (!(nl_binary_71)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_76_0 = nl_local_11;
    const uint8_t nl_int_76_1 = 83;
    const _Bool nl_binary_76 = (_Bool)((uintmax_t)nl_int_76_0 == (uintmax_t)nl_int_76_1);
    if (!(nl_binary_76)) {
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
