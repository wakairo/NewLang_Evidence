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
typedef struct { uint8_t tag; union { uint8_t some; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, some) == 1 && sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1, "NewLang payload target layout");
typedef struct { nl_type_10 elements[4]; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 8 && _Alignof(nl_type_11) == 1, "NewLang Array target layout");
typedef struct { const nl_type_10 *data; size_t length; } nl_read_span_type_11;
typedef struct { nl_type_10 *data; size_t length; } nl_write_span_type_11;
static uint8_t nl_fn_10(const uint8_t nl_local_5, const uint8_t nl_local_6);
static void nl_fn_11(void);

static uint8_t nl_fn_10(const uint8_t nl_local_5, const uint8_t nl_local_6)
{
    (void)nl_local_5;
    (void)nl_local_6;
    (void)nl_local_6;
    return nl_local_5;
}

static void nl_fn_11(void)
{
    nl_type_10 nl_result_3 = {.tag = 1};
    const nl_type_10 nl_element_3 = nl_result_3;
    nl_type_10 nl_result_5 = {.tag = 2, .some = 39};
    const nl_type_10 nl_element_5 = nl_result_5;
    nl_type_10 nl_result_6 = {.tag = 1};
    const nl_type_10 nl_element_6 = nl_result_6;
    nl_type_10 nl_result_7 = {.tag = 1};
    const nl_type_10 nl_element_7 = nl_result_7;
    const nl_type_11 nl_array_2 = { .elements = { nl_element_3, nl_element_5, nl_element_6, nl_element_7, } };
    const nl_type_11 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    nl_type_11 nl_local_2 = nl_local_1;
    (void)nl_local_2;
    uint8_t nl_local_3 = 91;
    (void)nl_local_3;
    const uint8_t nl_actual_16_0 = nl_local_3;
    uint8_t nl_block_result_18;
    {
        {
            uint8_t *const nl_local_4 = &nl_local_3;
            (void)nl_local_4;
            const uint8_t nl_incoming_21 = 7;
            *nl_local_4 = nl_incoming_21;
        }
        nl_block_result_18 = 0;
    }
    const uint8_t nl_actual_16_1 = nl_block_result_18;
    const uint8_t nl_call_16 = nl_fn_10(nl_actual_16_0, nl_actual_16_1);
    const uint8_t nl_local_7 = nl_call_16;
    (void)nl_local_7;
    nl_type_10 nl_loan_result_28;
    {
        nl_type_11 *const nl_local_8 = &nl_local_2;
        (void)nl_local_8;
        nl_type_11 *const nl_actual_31_0 = nl_local_8;
        const nl_write_span_type_11 nl_span_31 = { nl_actual_31_0->elements, 4 };
        (void)nl_span_31;
        const nl_write_span_type_11 nl_actual_34_0 = nl_span_31;
        const size_t nl_actual_34_1 = ((size_t)UINTMAX_C(1));
        const size_t nl_actual_34_2 = ((size_t)UINTMAX_C(1));
        const nl_write_span_type_11 nl_span_34 = { nl_actual_34_2 ? nl_actual_34_0.data + nl_actual_34_1 : NULL, nl_actual_34_2 };
        (void)nl_span_34;
        const nl_write_span_type_11 nl_local_9 = nl_span_34;
        (void)nl_local_9;
        const nl_write_span_type_11 nl_actual_40_0 = nl_local_9;
        const size_t nl_actual_40_1 = ((size_t)UINTMAX_C(0));
        nl_type_10 *const nl_span_40 = nl_actual_40_0.data + nl_actual_40_1;
        (void)nl_span_40;
        nl_type_10 nl_result_42 = {.tag = 2, .some = 73};
        const nl_type_10 nl_incoming_37 = nl_result_42;
        const nl_type_10 nl_replace_old_37 = *nl_span_40;
        *nl_span_40 = nl_incoming_37;
        nl_loan_result_28 = nl_replace_old_37;
    }
    const nl_type_10 nl_local_10 = nl_loan_result_28;
    (void)nl_local_10;
    nl_type_10 nl_loan_result_45;
    {
        const nl_type_11 *const nl_local_11 = &nl_local_2;
        (void)nl_local_11;
        const nl_type_11 *const nl_actual_48_0 = nl_local_11;
        const nl_read_span_type_11 nl_span_48 = { nl_actual_48_0->elements, 4 };
        (void)nl_span_48;
        const nl_read_span_type_11 nl_actual_50_0 = nl_span_48;
        const size_t nl_actual_50_1 = ((size_t)UINTMAX_C(1));
        const nl_type_10 *const nl_span_50 = nl_actual_50_0.data + nl_actual_50_1;
        (void)nl_span_50;
        const nl_type_10 nl_read_51 = *nl_span_50;
        nl_loan_result_45 = nl_read_51;
    }
    const nl_type_10 nl_local_12 = nl_loan_result_45;
    (void)nl_local_12;
    nl_type_10 nl_loan_result_54;
    {
        const nl_type_11 *const nl_local_13 = &nl_local_2;
        (void)nl_local_13;
        const nl_type_11 *const nl_actual_57_0 = nl_local_13;
        const nl_read_span_type_11 nl_span_57 = { nl_actual_57_0->elements, 4 };
        (void)nl_span_57;
        const nl_read_span_type_11 nl_actual_59_0 = nl_span_57;
        const size_t nl_actual_59_1 = ((size_t)UINTMAX_C(0));
        const nl_type_10 *const nl_span_59 = nl_actual_59_0.data + nl_actual_59_1;
        (void)nl_span_59;
        const nl_type_10 nl_read_60 = *nl_span_59;
        nl_loan_result_54 = nl_read_60;
    }
    const nl_type_10 nl_local_14 = nl_loan_result_54;
    (void)nl_local_14;
    nl_type_10 nl_loan_result_63;
    {
        const nl_type_11 *const nl_local_15 = &nl_local_1;
        (void)nl_local_15;
        const nl_type_11 *const nl_actual_66_0 = nl_local_15;
        const nl_read_span_type_11 nl_span_66 = { nl_actual_66_0->elements, 4 };
        (void)nl_span_66;
        const nl_read_span_type_11 nl_actual_68_0 = nl_span_66;
        const size_t nl_actual_68_1 = ((size_t)UINTMAX_C(1));
        const nl_type_10 *const nl_span_68 = nl_actual_68_0.data + nl_actual_68_1;
        (void)nl_span_68;
        const nl_type_10 nl_read_69 = *nl_span_68;
        nl_loan_result_63 = nl_read_69;
    }
    const nl_type_10 nl_local_16 = nl_loan_result_63;
    (void)nl_local_16;
    const nl_type_10 nl_matched_1_73 = nl_local_10;
    uint8_t nl_match_value_1_73;
    switch (nl_matched_1_73.tag) {
    case 1: {
        nl_match_value_1_73 = 0;
        break;
    }
    case 2: {
        const uint8_t nl_local_17 = nl_matched_1_73.some;
        (void)nl_local_17;
        nl_match_value_1_73 = nl_local_17;
        break;
    }
    default: abort();
    }
    const uint8_t nl_local_17 = nl_match_value_1_73;
    (void)nl_local_17;
    const nl_type_10 nl_matched_1_77 = nl_local_12;
    uint8_t nl_match_value_1_77;
    switch (nl_matched_1_77.tag) {
    case 1: {
        nl_match_value_1_77 = 0;
        break;
    }
    case 2: {
        const uint8_t nl_local_18 = nl_matched_1_77.some;
        (void)nl_local_18;
        nl_match_value_1_77 = nl_local_18;
        break;
    }
    default: abort();
    }
    const uint8_t nl_local_18 = nl_match_value_1_77;
    (void)nl_local_18;
    const nl_type_10 nl_matched_1_81 = nl_local_14;
    uint8_t nl_match_value_1_81;
    switch (nl_matched_1_81.tag) {
    case 1: {
        nl_match_value_1_81 = 12;
        break;
    }
    case 2: {
        const uint8_t nl_local_19 = nl_matched_1_81.some;
        (void)nl_local_19;
        nl_match_value_1_81 = nl_local_19;
        break;
    }
    default: abort();
    }
    const uint8_t nl_local_19 = nl_match_value_1_81;
    (void)nl_local_19;
    const nl_type_10 nl_matched_1_85 = nl_local_16;
    uint8_t nl_match_value_1_85;
    switch (nl_matched_1_85.tag) {
    case 1: {
        nl_match_value_1_85 = 0;
        break;
    }
    case 2: {
        const uint8_t nl_local_20 = nl_matched_1_85.some;
        (void)nl_local_20;
        nl_match_value_1_85 = nl_local_20;
        break;
    }
    default: abort();
    }
    const uint8_t nl_local_20 = nl_match_value_1_85;
    (void)nl_local_20;
    const uint8_t nl_int_90_0 = nl_local_7;
    const uint8_t nl_int_90_1 = 91;
    const _Bool nl_binary_90 = (_Bool)((uintmax_t)nl_int_90_0 == (uintmax_t)nl_int_90_1);
    if (!(nl_binary_90)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_95_0 = nl_local_3;
    const uint8_t nl_int_95_1 = 7;
    const _Bool nl_binary_95 = (_Bool)((uintmax_t)nl_int_95_0 == (uintmax_t)nl_int_95_1);
    if (!(nl_binary_95)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_100_0 = nl_local_17;
    const uint8_t nl_int_100_1 = 39;
    const _Bool nl_binary_100 = (_Bool)((uintmax_t)nl_int_100_0 == (uintmax_t)nl_int_100_1);
    if (!(nl_binary_100)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_105_0 = nl_local_18;
    const uint8_t nl_int_105_1 = 73;
    const _Bool nl_binary_105 = (_Bool)((uintmax_t)nl_int_105_0 == (uintmax_t)nl_int_105_1);
    if (!(nl_binary_105)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_110_0 = nl_local_19;
    const uint8_t nl_int_110_1 = 12;
    const _Bool nl_binary_110 = (_Bool)((uintmax_t)nl_int_110_0 == (uintmax_t)nl_int_110_1);
    if (!(nl_binary_110)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_115_0 = nl_local_20;
    const uint8_t nl_int_115_1 = 39;
    const _Bool nl_binary_115 = (_Bool)((uintmax_t)nl_int_115_0 == (uintmax_t)nl_int_115_1);
    if (!(nl_binary_115)) {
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
