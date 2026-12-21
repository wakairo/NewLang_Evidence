#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
typedef struct { uint8_t tag; union { uint8_t variant_2; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_2) == 1 && sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1, "NewLang payload target layout");
static nl_type_10 nl_fn_11(const nl_type_10 *const nl_local_4);
static nl_type_10 nl_fn_12(nl_type_10 *const nl_local_7, const nl_type_10 nl_local_8);
static uint8_t nl_fn_13(const nl_type_10 nl_local_13);
static void nl_fn_10(void);

static nl_type_10 nl_fn_11(const nl_type_10 *const nl_local_4)
{
    (void)nl_local_4;
    const nl_type_10 nl_read_3 = *nl_local_4;
    return nl_read_3;
}

static nl_type_10 nl_fn_12(nl_type_10 *const nl_local_7, const nl_type_10 nl_local_8)
{
    (void)nl_local_7;
    (void)nl_local_8;
    const nl_type_10 nl_incoming_2 = nl_local_8;
    const nl_type_10 nl_replace_old_2 = *nl_local_7;
    *nl_local_7 = nl_incoming_2;
    return nl_replace_old_2;
}

static uint8_t nl_fn_13(const nl_type_10 nl_local_13)
{
    (void)nl_local_13;
    const nl_type_10 nl_matched_1_3 = nl_local_13;
    uint8_t nl_match_value_1_3;
    switch (nl_matched_1_3.tag) {
    case 2: {
        const uint8_t nl_local_14 = nl_matched_1_3.variant_2;
        (void)nl_local_14;
        nl_match_value_1_3 = nl_local_14;
        break;
    }
    case 1: {
        nl_match_value_1_3 = 47;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_3;
}

static void nl_fn_10(void)
{
    nl_type_10 nl_result_3 = {.tag = 2, .variant_2 = 23};
    nl_type_10 nl_local_1 = nl_result_3;
    (void)nl_local_1;
    nl_type_10 nl_result_7 = {.tag = 2, .variant_2 = 23};
    const nl_type_10 nl_local_2 = nl_result_7;
    (void)nl_local_2;
    nl_type_10 nl_loan_result_10;
    {
        const nl_type_10 *const nl_local_3 = &nl_local_1;
        (void)nl_local_3;
        const nl_type_10 *const nl_actual_12_0 = nl_local_3;
        const nl_type_10 nl_call_12 = nl_fn_11(nl_actual_12_0);
        nl_loan_result_10 = nl_call_12;
    }
    const nl_type_10 nl_local_5 = nl_loan_result_10;
    (void)nl_local_5;
    nl_type_10 nl_loan_result_16;
    {
        nl_type_10 *const nl_local_6 = &nl_local_1;
        (void)nl_local_6;
        nl_type_10 *const nl_actual_18_0 = nl_local_6;
        nl_type_10 nl_result_20 = {.tag = 1};
        const nl_type_10 nl_actual_18_1 = nl_result_20;
        const nl_type_10 nl_call_18 = nl_fn_12(nl_actual_18_0, nl_actual_18_1);
        nl_loan_result_16 = nl_call_18;
    }
    const nl_type_10 nl_local_9 = nl_loan_result_16;
    (void)nl_local_9;
    nl_type_10 nl_loan_result_23;
    {
        const nl_type_10 *const nl_local_10 = &nl_local_1;
        (void)nl_local_10;
        const nl_type_10 *const nl_actual_25_0 = nl_local_10;
        const nl_type_10 nl_call_25 = nl_fn_11(nl_actual_25_0);
        nl_loan_result_23 = nl_call_25;
    }
    const nl_type_10 nl_local_12 = nl_loan_result_23;
    (void)nl_local_12;
    const nl_type_10 nl_actual_29_0 = nl_local_5;
    const uint8_t nl_call_29 = nl_fn_13(nl_actual_29_0);
    const uint8_t nl_local_14 = nl_call_29;
    (void)nl_local_14;
    const nl_type_10 nl_actual_33_0 = nl_local_9;
    const uint8_t nl_call_33 = nl_fn_13(nl_actual_33_0);
    const uint8_t nl_local_16 = nl_call_33;
    (void)nl_local_16;
    const nl_type_10 nl_actual_37_0 = nl_local_12;
    const uint8_t nl_call_37 = nl_fn_13(nl_actual_37_0);
    const uint8_t nl_local_18 = nl_call_37;
    (void)nl_local_18;
    const nl_type_10 nl_actual_41_0 = nl_local_2;
    const uint8_t nl_call_41 = nl_fn_13(nl_actual_41_0);
    const uint8_t nl_local_20 = nl_call_41;
    (void)nl_local_20;
    const uint8_t nl_int_47_0 = nl_local_14;
    const uint8_t nl_int_47_1 = 23;
    const _Bool nl_binary_47 = (_Bool)((uintmax_t)nl_int_47_0 == (uintmax_t)nl_int_47_1);
    if (!(nl_binary_47)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_52_0 = nl_local_16;
    const uint8_t nl_int_52_1 = 23;
    const _Bool nl_binary_52 = (_Bool)((uintmax_t)nl_int_52_0 == (uintmax_t)nl_int_52_1);
    if (!(nl_binary_52)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_57_0 = nl_local_18;
    const uint8_t nl_int_57_1 = 47;
    const _Bool nl_binary_57 = (_Bool)((uintmax_t)nl_int_57_0 == (uintmax_t)nl_int_57_1);
    if (!(nl_binary_57)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_62_0 = nl_local_20;
    const uint8_t nl_int_62_1 = 23;
    const _Bool nl_binary_62 = (_Bool)((uintmax_t)nl_int_62_0 == (uintmax_t)nl_int_62_1);
    if (!(nl_binary_62)) {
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
