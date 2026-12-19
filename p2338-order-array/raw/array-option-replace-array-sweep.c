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
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    nl_type_10 nl_result_3 = {.tag = 2, .some = 17};
    const nl_type_10 nl_local_1 = nl_result_3;
    (void)nl_local_1;
    const nl_type_10 nl_element_7 = nl_local_1;
    nl_type_10 nl_result_8 = {.tag = 1};
    const nl_type_10 nl_element_8 = nl_result_8;
    nl_type_10 nl_result_10 = {.tag = 2, .some = 61};
    const nl_type_10 nl_element_10 = nl_result_10;
    nl_type_10 nl_result_11 = {.tag = 1};
    const nl_type_10 nl_element_11 = nl_result_11;
    const nl_type_11 nl_array_6 = { .elements = { nl_element_7, nl_element_8, nl_element_10, nl_element_11, } };
    const nl_type_11 nl_local_2 = nl_array_6;
    (void)nl_local_2;
    nl_type_11 nl_local_3 = nl_local_2;
    (void)nl_local_3;
    nl_type_10 nl_loan_result_17;
    {
        nl_type_11 *const nl_local_4 = &nl_local_3;
        (void)nl_local_4;
        nl_type_10 *const nl_span_20 = (nl_local_4)->elements;
        (void)nl_span_20;
        (void)(((size_t)UINTMAX_C(1)));
        nl_type_10 *const nl_span_23 = nl_span_20 + ((size_t)UINTMAX_C(2));
        (void)nl_span_23;
        nl_type_10 *const nl_local_5 = nl_span_23;
        (void)nl_local_5;
        nl_type_10 *const nl_span_29 = nl_local_5 + ((size_t)UINTMAX_C(0));
        (void)nl_span_29;
        nl_type_10 nl_result_31 = {.tag = 2, .some = 73};
        const nl_type_10 nl_incoming_26 = nl_result_31;
        const nl_type_10 nl_replace_old_26 = *nl_span_29;
        *nl_span_29 = nl_incoming_26;
        nl_loan_result_17 = nl_replace_old_26;
    }
    const nl_type_10 nl_local_6 = nl_loan_result_17;
    (void)nl_local_6;
    nl_type_10 nl_loan_result_34;
    {
        const nl_type_11 *const nl_local_7 = &nl_local_3;
        (void)nl_local_7;
        const nl_type_10 *const nl_span_37 = (nl_local_7)->elements;
        (void)nl_span_37;
        const nl_type_10 *const nl_span_39 = nl_span_37 + ((size_t)UINTMAX_C(2));
        (void)nl_span_39;
        const nl_type_10 nl_read_40 = *nl_span_39;
        nl_loan_result_34 = nl_read_40;
    }
    const nl_type_10 nl_local_8 = nl_loan_result_34;
    (void)nl_local_8;
    nl_type_10 nl_loan_result_43;
    {
        const nl_type_11 *const nl_local_9 = &nl_local_3;
        (void)nl_local_9;
        const nl_type_10 *const nl_span_46 = (nl_local_9)->elements;
        (void)nl_span_46;
        const nl_type_10 *const nl_span_48 = nl_span_46 + ((size_t)UINTMAX_C(0));
        (void)nl_span_48;
        const nl_type_10 nl_read_49 = *nl_span_48;
        nl_loan_result_43 = nl_read_49;
    }
    const nl_type_10 nl_local_10 = nl_loan_result_43;
    (void)nl_local_10;
    nl_type_10 nl_loan_result_52;
    {
        const nl_type_11 *const nl_local_11 = &nl_local_2;
        (void)nl_local_11;
        const nl_type_10 *const nl_span_55 = (nl_local_11)->elements;
        (void)nl_span_55;
        const nl_type_10 *const nl_span_57 = nl_span_55 + ((size_t)UINTMAX_C(2));
        (void)nl_span_57;
        const nl_type_10 nl_read_58 = *nl_span_57;
        nl_loan_result_52 = nl_read_58;
    }
    const nl_type_10 nl_local_12 = nl_loan_result_52;
    (void)nl_local_12;
    const nl_type_10 nl_matched_1_62 = nl_local_6;
    uint8_t nl_match_value_1_62;
    switch (nl_matched_1_62.tag) {
    case 1: {
        nl_match_value_1_62 = 0;
        break;
    }
    case 2: {
        const uint8_t nl_local_13 = nl_matched_1_62.some;
        (void)nl_local_13;
        nl_match_value_1_62 = nl_local_13;
        break;
    }
    default: abort();
    }
    const uint8_t nl_local_13 = nl_match_value_1_62;
    (void)nl_local_13;
    const nl_type_10 nl_matched_1_66 = nl_local_8;
    uint8_t nl_match_value_1_66;
    switch (nl_matched_1_66.tag) {
    case 1: {
        nl_match_value_1_66 = 0;
        break;
    }
    case 2: {
        const uint8_t nl_local_14 = nl_matched_1_66.some;
        (void)nl_local_14;
        nl_match_value_1_66 = nl_local_14;
        break;
    }
    default: abort();
    }
    const uint8_t nl_local_14 = nl_match_value_1_66;
    (void)nl_local_14;
    const nl_type_10 nl_matched_1_70 = nl_local_10;
    uint8_t nl_match_value_1_70;
    switch (nl_matched_1_70.tag) {
    case 1: {
        nl_match_value_1_70 = 0;
        break;
    }
    case 2: {
        const uint8_t nl_local_15 = nl_matched_1_70.some;
        (void)nl_local_15;
        nl_match_value_1_70 = nl_local_15;
        break;
    }
    default: abort();
    }
    const uint8_t nl_local_15 = nl_match_value_1_70;
    (void)nl_local_15;
    const nl_type_10 nl_matched_1_74 = nl_local_12;
    uint8_t nl_match_value_1_74;
    switch (nl_matched_1_74.tag) {
    case 1: {
        nl_match_value_1_74 = 0;
        break;
    }
    case 2: {
        const uint8_t nl_local_16 = nl_matched_1_74.some;
        (void)nl_local_16;
        nl_match_value_1_74 = nl_local_16;
        break;
    }
    default: abort();
    }
    const uint8_t nl_local_16 = nl_match_value_1_74;
    (void)nl_local_16;
    const uint8_t nl_int_79_0 = nl_local_13;
    const uint8_t nl_int_79_1 = 61;
    const _Bool nl_binary_79 = (_Bool)((uintmax_t)nl_int_79_0 == (uintmax_t)nl_int_79_1);
    if (!(nl_binary_79)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_84_0 = nl_local_14;
    const uint8_t nl_int_84_1 = 73;
    const _Bool nl_binary_84 = (_Bool)((uintmax_t)nl_int_84_0 == (uintmax_t)nl_int_84_1);
    if (!(nl_binary_84)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_89_0 = nl_local_15;
    const uint8_t nl_int_89_1 = 17;
    const _Bool nl_binary_89 = (_Bool)((uintmax_t)nl_int_89_0 == (uintmax_t)nl_int_89_1);
    if (!(nl_binary_89)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_94_0 = nl_local_16;
    const uint8_t nl_int_94_1 = 61;
    const _Bool nl_binary_94 = (_Bool)((uintmax_t)nl_int_94_0 == (uintmax_t)nl_int_94_1);
    if (!(nl_binary_94)) {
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
