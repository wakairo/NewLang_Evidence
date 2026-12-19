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
static nl_type_10 nl_fn_11(const nl_type_10 nl_local_2, const _Bool nl_local_3);
static void nl_fn_10(void);

static nl_type_10 nl_fn_11(const nl_type_10 nl_local_2, const _Bool nl_local_3)
{
    (void)nl_local_2;
    (void)nl_local_3;
    nl_type_10 nl_local_4 = nl_local_2;
    (void)nl_local_4;
    if (nl_local_3) {
        {
            nl_type_10 *const nl_local_5 = &nl_local_4;
            (void)nl_local_5;
            nl_type_10 *const nl_actual_6_0 = nl_local_5;
            const nl_write_span_type_10 nl_span_6 = { nl_actual_6_0->elements, 2 };
            (void)nl_span_6;
            const nl_write_span_type_10 nl_actual_8_0 = nl_span_6;
            const size_t nl_actual_8_1 = ((size_t)UINTMAX_C(1));
            uint8_t *const nl_span_8 = nl_actual_8_0.data + nl_actual_8_1;
            (void)nl_span_8;
            const uint8_t nl_incoming_4 = 72;
            const uint8_t nl_replace_old_4 = *nl_span_8;
            *nl_span_8 = nl_incoming_4;
            (void)nl_replace_old_4;
        }
    } else {
        {
            nl_type_10 *const nl_local_5 = &nl_local_4;
            (void)nl_local_5;
            nl_type_10 *const nl_actual_6_0 = nl_local_5;
            const nl_write_span_type_10 nl_span_6 = { nl_actual_6_0->elements, 2 };
            (void)nl_span_6;
            const nl_write_span_type_10 nl_actual_8_0 = nl_span_6;
            const size_t nl_actual_8_1 = ((size_t)UINTMAX_C(1));
            uint8_t *const nl_span_8 = nl_actual_8_0.data + nl_actual_8_1;
            (void)nl_span_8;
            const uint8_t nl_incoming_4 = 79;
            const uint8_t nl_replace_old_4 = *nl_span_8;
            *nl_span_8 = nl_incoming_4;
            (void)nl_replace_old_4;
        }
    }
    return nl_local_4;
}

static void nl_fn_10(void)
{
    const uint8_t nl_element_3 = 31;
    const uint8_t nl_element_4 = 54;
    const nl_type_10 nl_array_2 = { .elements = { nl_element_3, nl_element_4, } };
    const nl_type_10 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    const nl_type_10 nl_actual_7_0 = nl_local_1;
    const uint8_t nl_int_11_0 = 1;
    const uint8_t nl_int_11_1 = 1;
    const _Bool nl_binary_11 = (_Bool)((uintmax_t)nl_int_11_0 == (uintmax_t)nl_int_11_1);
    const _Bool nl_actual_7_1 = nl_binary_11;
    const nl_type_10 nl_call_7 = nl_fn_11(nl_actual_7_0, nl_actual_7_1);
    const nl_type_10 nl_local_5 = nl_call_7;
    (void)nl_local_5;
    const nl_type_10 nl_actual_14_0 = nl_local_1;
    const uint8_t nl_int_18_0 = 0;
    const uint8_t nl_int_18_1 = 1;
    const _Bool nl_binary_18 = (_Bool)((uintmax_t)nl_int_18_0 == (uintmax_t)nl_int_18_1);
    const _Bool nl_actual_14_1 = nl_binary_18;
    const nl_type_10 nl_call_14 = nl_fn_11(nl_actual_14_0, nl_actual_14_1);
    const nl_type_10 nl_local_9 = nl_call_14;
    (void)nl_local_9;
    uint8_t nl_loan_result_21;
    {
        const nl_type_10 *const nl_local_10 = &nl_local_5;
        (void)nl_local_10;
        const nl_type_10 *const nl_actual_24_0 = nl_local_10;
        const nl_read_span_type_10 nl_span_24 = { nl_actual_24_0->elements, 2 };
        (void)nl_span_24;
        const nl_read_span_type_10 nl_actual_26_0 = nl_span_24;
        const size_t nl_actual_26_1 = ((size_t)UINTMAX_C(1));
        const uint8_t *const nl_span_26 = nl_actual_26_0.data + nl_actual_26_1;
        (void)nl_span_26;
        const uint8_t nl_read_27 = *nl_span_26;
        nl_loan_result_21 = nl_read_27;
    }
    const uint8_t nl_local_11 = nl_loan_result_21;
    (void)nl_local_11;
    uint8_t nl_loan_result_30;
    {
        const nl_type_10 *const nl_local_12 = &nl_local_9;
        (void)nl_local_12;
        const nl_type_10 *const nl_actual_33_0 = nl_local_12;
        const nl_read_span_type_10 nl_span_33 = { nl_actual_33_0->elements, 2 };
        (void)nl_span_33;
        const nl_read_span_type_10 nl_actual_35_0 = nl_span_33;
        const size_t nl_actual_35_1 = ((size_t)UINTMAX_C(1));
        const uint8_t *const nl_span_35 = nl_actual_35_0.data + nl_actual_35_1;
        (void)nl_span_35;
        const uint8_t nl_read_36 = *nl_span_35;
        nl_loan_result_30 = nl_read_36;
    }
    const uint8_t nl_local_13 = nl_loan_result_30;
    (void)nl_local_13;
    uint8_t nl_loan_result_39;
    {
        const nl_type_10 *const nl_local_14 = &nl_local_9;
        (void)nl_local_14;
        const nl_type_10 *const nl_actual_42_0 = nl_local_14;
        const nl_read_span_type_10 nl_span_42 = { nl_actual_42_0->elements, 2 };
        (void)nl_span_42;
        const nl_read_span_type_10 nl_actual_44_0 = nl_span_42;
        const size_t nl_actual_44_1 = ((size_t)UINTMAX_C(0));
        const uint8_t *const nl_span_44 = nl_actual_44_0.data + nl_actual_44_1;
        (void)nl_span_44;
        const uint8_t nl_read_45 = *nl_span_44;
        nl_loan_result_39 = nl_read_45;
    }
    const uint8_t nl_local_15 = nl_loan_result_39;
    (void)nl_local_15;
    uint8_t nl_loan_result_48;
    {
        const nl_type_10 *const nl_local_16 = &nl_local_1;
        (void)nl_local_16;
        const nl_type_10 *const nl_actual_51_0 = nl_local_16;
        const nl_read_span_type_10 nl_span_51 = { nl_actual_51_0->elements, 2 };
        (void)nl_span_51;
        const nl_read_span_type_10 nl_actual_53_0 = nl_span_51;
        const size_t nl_actual_53_1 = ((size_t)UINTMAX_C(1));
        const uint8_t *const nl_span_53 = nl_actual_53_0.data + nl_actual_53_1;
        (void)nl_span_53;
        const uint8_t nl_read_54 = *nl_span_53;
        nl_loan_result_48 = nl_read_54;
    }
    const uint8_t nl_local_17 = nl_loan_result_48;
    (void)nl_local_17;
    const uint8_t nl_int_59_0 = nl_local_11;
    const uint8_t nl_int_59_1 = 72;
    const _Bool nl_binary_59 = (_Bool)((uintmax_t)nl_int_59_0 == (uintmax_t)nl_int_59_1);
    if (!(nl_binary_59)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_64_0 = nl_local_13;
    const uint8_t nl_int_64_1 = 79;
    const _Bool nl_binary_64 = (_Bool)((uintmax_t)nl_int_64_0 == (uintmax_t)nl_int_64_1);
    if (!(nl_binary_64)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_69_0 = nl_local_15;
    const uint8_t nl_int_69_1 = 31;
    const _Bool nl_binary_69 = (_Bool)((uintmax_t)nl_int_69_0 == (uintmax_t)nl_int_69_1);
    if (!(nl_binary_69)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_74_0 = nl_local_17;
    const uint8_t nl_int_74_1 = 54;
    const _Bool nl_binary_74 = (_Bool)((uintmax_t)nl_int_74_0 == (uintmax_t)nl_int_74_1);
    if (!(nl_binary_74)) {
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
