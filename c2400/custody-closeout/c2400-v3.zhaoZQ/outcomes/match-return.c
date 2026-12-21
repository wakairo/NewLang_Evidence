#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
typedef struct { uint8_t f0; uint8_t f1; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 2 && _Alignof(nl_type_11) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 1, "NewLang nominal field layout");
typedef struct { uint8_t tag; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 1 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
static nl_type_11 nl_fn_11(nl_type_11 *const nl_local_4, const nl_type_10 nl_local_5);
static void nl_fn_10(void);

static nl_type_11 nl_fn_11(nl_type_11 *const nl_local_4, const nl_type_10 nl_local_5)
{
    (void)nl_local_4;
    (void)nl_local_5;
    const nl_type_10 nl_matched_1_3 = nl_local_5;
    switch (nl_matched_1_3.tag) {
    case 1: {
        const nl_type_11 nl_read_3 = *nl_local_4;
        return nl_read_3;
    }
    case 2: {
        break;
    }
    default: abort();
    }
    uint8_t *const nl_field_ref_9 = &(nl_local_4->f0);
    const uint8_t nl_incoming_7 = 53;
    const uint8_t nl_replace_old_7 = *nl_field_ref_9;
    *nl_field_ref_9 = nl_incoming_7;
    const uint8_t nl_local_6 = nl_replace_old_7;
    (void)nl_local_6;
    const uint8_t nl_int_15_0 = nl_local_6;
    const uint8_t nl_int_15_1 = 29;
    const _Bool nl_binary_15 = (_Bool)((uintmax_t)nl_int_15_0 == (uintmax_t)nl_int_15_1);
    if (!(nl_binary_15)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_11 nl_read_19 = *nl_local_4;
    return nl_read_19;
}

static void nl_fn_10(void)
{
    const uint8_t nl_member_4 = 29;
    const uint8_t nl_member_6 = 83;
    const nl_type_11 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    nl_type_11 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const uint8_t nl_member_11 = 29;
    const uint8_t nl_member_13 = 97;
    const nl_type_11 nl_product_9 = { .f0 = nl_member_11, .f1 = nl_member_13, };
    nl_type_11 nl_local_2 = nl_product_9;
    (void)nl_local_2;
    nl_type_11 nl_loan_result_16;
    {
        nl_type_11 *const nl_local_3 = &nl_local_1;
        (void)nl_local_3;
        nl_type_11 *const nl_actual_18_0 = nl_local_3;
        nl_type_10 nl_result_20 = {.tag = 1};
        const nl_type_10 nl_actual_18_1 = nl_result_20;
        const nl_type_11 nl_call_18 = nl_fn_11(nl_actual_18_0, nl_actual_18_1);
        nl_loan_result_16 = nl_call_18;
    }
    const nl_type_11 nl_local_7 = nl_loan_result_16;
    (void)nl_local_7;
    nl_type_11 nl_loan_result_23;
    {
        nl_type_11 *const nl_local_8 = &nl_local_2;
        (void)nl_local_8;
        nl_type_11 *const nl_actual_25_0 = nl_local_8;
        nl_type_10 nl_result_27 = {.tag = 2};
        const nl_type_10 nl_actual_25_1 = nl_result_27;
        const nl_type_11 nl_call_25 = nl_fn_11(nl_actual_25_0, nl_actual_25_1);
        nl_loan_result_23 = nl_call_25;
    }
    const nl_type_11 nl_local_12 = nl_loan_result_23;
    (void)nl_local_12;
    const uint8_t nl_int_32_0 = nl_local_7.f0;
    const uint8_t nl_int_32_1 = 29;
    const _Bool nl_binary_32 = (_Bool)((uintmax_t)nl_int_32_0 == (uintmax_t)nl_int_32_1);
    if (!(nl_binary_32)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_37_0 = nl_local_1.f0;
    const uint8_t nl_int_37_1 = 29;
    const _Bool nl_binary_37 = (_Bool)((uintmax_t)nl_int_37_0 == (uintmax_t)nl_int_37_1);
    if (!(nl_binary_37)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_42_0 = nl_local_12.f0;
    const uint8_t nl_int_42_1 = 53;
    const _Bool nl_binary_42 = (_Bool)((uintmax_t)nl_int_42_0 == (uintmax_t)nl_int_42_1);
    if (!(nl_binary_42)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_47_0 = nl_local_2.f0;
    const uint8_t nl_int_47_1 = 53;
    const _Bool nl_binary_47 = (_Bool)((uintmax_t)nl_int_47_0 == (uintmax_t)nl_int_47_1);
    if (!(nl_binary_47)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_52_0 = nl_local_1.f1;
    const uint8_t nl_int_52_1 = 83;
    const _Bool nl_binary_52 = (_Bool)((uintmax_t)nl_int_52_0 == (uintmax_t)nl_int_52_1);
    if (!(nl_binary_52)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_57_0 = nl_local_2.f1;
    const uint8_t nl_int_57_1 = 97;
    const _Bool nl_binary_57 = (_Bool)((uintmax_t)nl_int_57_0 == (uintmax_t)nl_int_57_1);
    if (!(nl_binary_57)) {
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
