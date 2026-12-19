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
static uint8_t nl_fn_11(const size_t nl_local_1);
static void nl_fn_10(void);

static uint8_t nl_fn_11(const size_t nl_local_1)
{
    (void)nl_local_1;
    const uint8_t nl_element_3 = 72;
    const uint8_t nl_element_4 = 203;
    const nl_type_10 nl_array_2 = { .elements = { nl_element_3, nl_element_4, } };
    const nl_type_10 nl_local_2 = nl_array_2;
    (void)nl_local_2;
    nl_type_10 nl_local_3 = nl_local_2;
    (void)nl_local_3;
    uint8_t nl_loan_result_10;
    {
        nl_type_10 *const nl_local_4 = &nl_local_3;
        (void)nl_local_4;
        uint8_t *const nl_span_13 = (nl_local_4)->elements;
        (void)nl_span_13;
        (void)(((size_t)UINTMAX_C(1)));
        uint8_t *const nl_span_16 = nl_span_13 + ((size_t)UINTMAX_C(1));
        (void)nl_span_16;
        uint8_t *const nl_local_5 = nl_span_16;
        (void)nl_local_5;
        (void)(nl_local_5);
        const size_t nl_local_6 = ((size_t)1);
        (void)nl_local_6;
        const _Bool nl_binary_25 = nl_local_1 < nl_local_6;
        if (!(nl_binary_25)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        uint8_t *const nl_span_31 = nl_local_5 + nl_local_1;
        (void)nl_span_31;
        const uint8_t nl_incoming_28 = 44;
        const uint8_t nl_replace_old_28 = *nl_span_31;
        *nl_span_31 = nl_incoming_28;
        nl_loan_result_10 = nl_replace_old_28;
    }
    const uint8_t nl_local_7 = nl_loan_result_10;
    (void)nl_local_7;
    uint8_t nl_loan_result_35;
    {
        const nl_type_10 *const nl_local_8 = &nl_local_3;
        (void)nl_local_8;
        const uint8_t *const nl_span_38 = (nl_local_8)->elements;
        (void)nl_span_38;
        const uint8_t *const nl_span_40 = nl_span_38 + ((size_t)UINTMAX_C(1));
        (void)nl_span_40;
        const uint8_t nl_read_41 = *nl_span_40;
        nl_loan_result_35 = nl_read_41;
    }
    const uint8_t nl_local_9 = nl_loan_result_35;
    (void)nl_local_9;
    uint8_t nl_loan_result_44;
    {
        const nl_type_10 *const nl_local_10 = &nl_local_3;
        (void)nl_local_10;
        const uint8_t *const nl_span_47 = (nl_local_10)->elements;
        (void)nl_span_47;
        const uint8_t *const nl_span_49 = nl_span_47 + ((size_t)UINTMAX_C(0));
        (void)nl_span_49;
        const uint8_t nl_read_50 = *nl_span_49;
        nl_loan_result_44 = nl_read_50;
    }
    const uint8_t nl_local_11 = nl_loan_result_44;
    (void)nl_local_11;
    uint8_t nl_loan_result_53;
    {
        const nl_type_10 *const nl_local_12 = &nl_local_2;
        (void)nl_local_12;
        const uint8_t *const nl_span_56 = (nl_local_12)->elements;
        (void)nl_span_56;
        const uint8_t *const nl_span_58 = nl_span_56 + ((size_t)UINTMAX_C(1));
        (void)nl_span_58;
        const uint8_t nl_read_59 = *nl_span_58;
        nl_loan_result_53 = nl_read_59;
    }
    const uint8_t nl_local_13 = nl_loan_result_53;
    (void)nl_local_13;
    const uint8_t nl_int_64_0 = nl_local_9;
    const uint8_t nl_int_64_1 = 44;
    const _Bool nl_binary_64 = (_Bool)((uintmax_t)nl_int_64_0 == (uintmax_t)nl_int_64_1);
    if (!(nl_binary_64)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_69_0 = nl_local_11;
    const uint8_t nl_int_69_1 = 72;
    const _Bool nl_binary_69 = (_Bool)((uintmax_t)nl_int_69_0 == (uintmax_t)nl_int_69_1);
    if (!(nl_binary_69)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_74_0 = nl_local_13;
    const uint8_t nl_int_74_1 = 203;
    const _Bool nl_binary_74 = (_Bool)((uintmax_t)nl_int_74_0 == (uintmax_t)nl_int_74_1);
    if (!(nl_binary_74)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return nl_local_7;
}

static void nl_fn_10(void)
{
    const size_t nl_actual_2_0 = ((size_t)UINTMAX_C(0));
    const uint8_t nl_call_2 = nl_fn_11(nl_actual_2_0);
    const uint8_t nl_local_14 = nl_call_2;
    (void)nl_local_14;
    const uint8_t nl_int_8_0 = nl_local_14;
    const uint8_t nl_int_8_1 = 203;
    const _Bool nl_binary_8 = (_Bool)((uintmax_t)nl_int_8_0 == (uintmax_t)nl_int_8_1);
    if (!(nl_binary_8)) {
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
