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
static uint8_t nl_fn_11(uint8_t *const nl_local_3, const nl_type_10 nl_local_4, const _Bool nl_local_5);
static void nl_fn_10(void);

static uint8_t nl_fn_11(uint8_t *const nl_local_3, const nl_type_10 nl_local_4, const _Bool nl_local_5)
{
    (void)nl_local_3;
    (void)nl_local_4;
    (void)nl_local_5;
    if (nl_local_5) {
        return 90;
    } else {
    }
    const nl_type_10 nl_matched_1_8 = nl_local_4;
    uint8_t nl_match_value_1_8;
    switch (nl_matched_1_8.tag) {
    case 1: {
        const uint8_t nl_incoming_2 = 51;
        const uint8_t nl_replace_old_2 = *nl_local_3;
        *nl_local_3 = nl_incoming_2;
        const uint8_t nl_local_6 = nl_replace_old_2;
        (void)nl_local_6;
        nl_match_value_1_8 = nl_local_6;
        break;
    }
    case 2: {
        return 39;
    }
    case 3: {
        const uint8_t nl_incoming_2 = 75;
        const uint8_t nl_replace_old_2 = *nl_local_3;
        *nl_local_3 = nl_incoming_2;
        const uint8_t nl_local_6 = nl_replace_old_2;
        (void)nl_local_6;
        nl_match_value_1_8 = 13;
        break;
    }
    default: abort();
    }
    const uint8_t nl_local_6 = nl_match_value_1_8;
    (void)nl_local_6;
    return nl_local_6;
}

static void nl_fn_10(void)
{
    const uint8_t nl_member_4 = 23;
    const uint8_t nl_member_6 = 27;
    const nl_type_11 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    nl_type_11 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    uint8_t nl_loan_result_9;
    {
        uint8_t *const nl_local_2 = &nl_local_1.f0;
        (void)nl_local_2;
        uint8_t *const nl_actual_11_0 = nl_local_2;
        nl_type_10 nl_result_13 = {.tag = 1};
        const nl_type_10 nl_actual_11_1 = nl_result_13;
        const _Bool nl_actual_11_2 = ((_Bool)0);
        const uint8_t nl_call_11 = nl_fn_11(nl_actual_11_0, nl_actual_11_1, nl_actual_11_2);
        nl_loan_result_9 = nl_call_11;
    }
    const uint8_t nl_local_7 = nl_loan_result_9;
    (void)nl_local_7;
    const uint8_t nl_int_19_0 = nl_local_7;
    const uint8_t nl_int_19_1 = 23;
    const _Bool nl_binary_19 = (_Bool)((uintmax_t)nl_int_19_0 == (uintmax_t)nl_int_19_1);
    if (!(nl_binary_19)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_24_0 = nl_local_1.f0;
    const uint8_t nl_int_24_1 = 51;
    const _Bool nl_binary_24 = (_Bool)((uintmax_t)nl_int_24_0 == (uintmax_t)nl_int_24_1);
    if (!(nl_binary_24)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_29_0 = nl_local_1.f1;
    const uint8_t nl_int_29_1 = 27;
    const _Bool nl_binary_29 = (_Bool)((uintmax_t)nl_int_29_0 == (uintmax_t)nl_int_29_1);
    if (!(nl_binary_29)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_member_34 = 23;
    const uint8_t nl_member_36 = 27;
    const nl_type_11 nl_product_32 = { .f0 = nl_member_34, .f1 = nl_member_36, };
    nl_type_11 nl_local_8 = nl_product_32;
    (void)nl_local_8;
    uint8_t nl_loan_result_39;
    {
        uint8_t *const nl_local_9 = &nl_local_8.f0;
        (void)nl_local_9;
        uint8_t *const nl_actual_41_0 = nl_local_9;
        nl_type_10 nl_result_43 = {.tag = 2};
        const nl_type_10 nl_actual_41_1 = nl_result_43;
        const _Bool nl_actual_41_2 = ((_Bool)0);
        const uint8_t nl_call_41 = nl_fn_11(nl_actual_41_0, nl_actual_41_1, nl_actual_41_2);
        nl_loan_result_39 = nl_call_41;
    }
    const uint8_t nl_local_14 = nl_loan_result_39;
    (void)nl_local_14;
    const uint8_t nl_int_49_0 = nl_local_14;
    const uint8_t nl_int_49_1 = 39;
    const _Bool nl_binary_49 = (_Bool)((uintmax_t)nl_int_49_0 == (uintmax_t)nl_int_49_1);
    if (!(nl_binary_49)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_54_0 = nl_local_8.f0;
    const uint8_t nl_int_54_1 = 23;
    const _Bool nl_binary_54 = (_Bool)((uintmax_t)nl_int_54_0 == (uintmax_t)nl_int_54_1);
    if (!(nl_binary_54)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_59_0 = nl_local_8.f1;
    const uint8_t nl_int_59_1 = 27;
    const _Bool nl_binary_59 = (_Bool)((uintmax_t)nl_int_59_0 == (uintmax_t)nl_int_59_1);
    if (!(nl_binary_59)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_member_64 = 23;
    const uint8_t nl_member_66 = 27;
    const nl_type_11 nl_product_62 = { .f0 = nl_member_64, .f1 = nl_member_66, };
    nl_type_11 nl_local_15 = nl_product_62;
    (void)nl_local_15;
    uint8_t nl_loan_result_69;
    {
        uint8_t *const nl_local_16 = &nl_local_15.f0;
        (void)nl_local_16;
        uint8_t *const nl_actual_71_0 = nl_local_16;
        nl_type_10 nl_result_73 = {.tag = 3};
        const nl_type_10 nl_actual_71_1 = nl_result_73;
        const _Bool nl_actual_71_2 = ((_Bool)0);
        const uint8_t nl_call_71 = nl_fn_11(nl_actual_71_0, nl_actual_71_1, nl_actual_71_2);
        nl_loan_result_69 = nl_call_71;
    }
    const uint8_t nl_local_21 = nl_loan_result_69;
    (void)nl_local_21;
    const uint8_t nl_int_79_0 = nl_local_21;
    const uint8_t nl_int_79_1 = 13;
    const _Bool nl_binary_79 = (_Bool)((uintmax_t)nl_int_79_0 == (uintmax_t)nl_int_79_1);
    if (!(nl_binary_79)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_84_0 = nl_local_15.f0;
    const uint8_t nl_int_84_1 = 75;
    const _Bool nl_binary_84 = (_Bool)((uintmax_t)nl_int_84_0 == (uintmax_t)nl_int_84_1);
    if (!(nl_binary_84)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_89_0 = nl_local_15.f1;
    const uint8_t nl_int_89_1 = 27;
    const _Bool nl_binary_89 = (_Bool)((uintmax_t)nl_int_89_0 == (uintmax_t)nl_int_89_1);
    if (!(nl_binary_89)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_member_94 = 23;
    const uint8_t nl_member_96 = 27;
    const nl_type_11 nl_product_92 = { .f0 = nl_member_94, .f1 = nl_member_96, };
    nl_type_11 nl_local_22 = nl_product_92;
    (void)nl_local_22;
    uint8_t nl_loan_result_99;
    {
        uint8_t *const nl_local_23 = &nl_local_22.f0;
        (void)nl_local_23;
        uint8_t *const nl_actual_101_0 = nl_local_23;
        nl_type_10 nl_result_103 = {.tag = 1};
        const nl_type_10 nl_actual_101_1 = nl_result_103;
        const _Bool nl_actual_101_2 = ((_Bool)1);
        const uint8_t nl_call_101 = nl_fn_11(nl_actual_101_0, nl_actual_101_1, nl_actual_101_2);
        nl_loan_result_99 = nl_call_101;
    }
    const uint8_t nl_local_28 = nl_loan_result_99;
    (void)nl_local_28;
    const uint8_t nl_int_109_0 = nl_local_28;
    const uint8_t nl_int_109_1 = 90;
    const _Bool nl_binary_109 = (_Bool)((uintmax_t)nl_int_109_0 == (uintmax_t)nl_int_109_1);
    if (!(nl_binary_109)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_114_0 = nl_local_22.f0;
    const uint8_t nl_int_114_1 = 23;
    const _Bool nl_binary_114 = (_Bool)((uintmax_t)nl_int_114_0 == (uintmax_t)nl_int_114_1);
    if (!(nl_binary_114)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_119_0 = nl_local_22.f1;
    const uint8_t nl_int_119_1 = 27;
    const _Bool nl_binary_119 = (_Bool)((uintmax_t)nl_int_119_0 == (uintmax_t)nl_int_119_1);
    if (!(nl_binary_119)) {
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
