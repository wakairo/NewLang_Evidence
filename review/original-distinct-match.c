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
static nl_type_11 nl_fn_11(const uint8_t *const nl_local_6, uint8_t *const nl_local_7, const nl_type_10 nl_local_8, const nl_type_11 nl_local_9);
static void nl_fn_10(void);

static nl_type_11 nl_fn_11(const uint8_t *const nl_local_6, uint8_t *const nl_local_7, const nl_type_10 nl_local_8, const nl_type_11 nl_local_9)
{
    (void)nl_local_6;
    (void)nl_local_7;
    (void)nl_local_8;
    (void)nl_local_9;
    const uint8_t nl_read_3 = *nl_local_6;
    const uint8_t nl_local_10 = nl_read_3;
    (void)nl_local_10;
    const nl_type_10 nl_matched_1_7 = nl_local_8;
    uint8_t nl_match_value_1_7;
    switch (nl_matched_1_7.tag) {
    case 1: {
        const uint8_t nl_incoming_2 = nl_local_9.f0;
        const uint8_t nl_replace_old_2 = *nl_local_7;
        *nl_local_7 = nl_incoming_2;
        const uint8_t nl_local_11 = nl_replace_old_2;
        (void)nl_local_11;
        nl_match_value_1_7 = nl_local_11;
        break;
    }
    case 2: {
        const uint8_t nl_incoming_2 = nl_local_9.f1;
        const uint8_t nl_replace_old_2 = *nl_local_7;
        *nl_local_7 = nl_incoming_2;
        const uint8_t nl_local_11 = nl_replace_old_2;
        (void)nl_local_11;
        (void)nl_local_11;
        nl_match_value_1_7 = 41;
        break;
    }
    default: abort();
    }
    const uint8_t nl_local_11 = nl_match_value_1_7;
    (void)nl_local_11;
    const uint8_t nl_member_12 = nl_local_11;
    const uint8_t nl_member_14 = nl_local_10;
    const nl_type_11 nl_product_10 = { .f0 = nl_member_12, .f1 = nl_member_14, };
    return nl_product_10;
}

static void nl_fn_10(void)
{
    const uint8_t nl_member_4 = 13;
    const uint8_t nl_member_6 = 15;
    const nl_type_11 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    const nl_type_11 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const uint8_t nl_member_11 = 23;
    const uint8_t nl_member_13 = 27;
    const nl_type_11 nl_product_9 = { .f0 = nl_member_11, .f1 = nl_member_13, };
    nl_type_11 nl_local_2 = nl_product_9;
    (void)nl_local_2;
    const uint8_t nl_member_18 = 33;
    const uint8_t nl_member_20 = 37;
    const nl_type_11 nl_product_16 = { .f0 = nl_member_18, .f1 = nl_member_20, };
    const nl_type_11 nl_local_3 = nl_product_16;
    (void)nl_local_3;
    nl_type_11 nl_loan_result_23;
    {
        const uint8_t *const nl_local_4 = &nl_local_1.f0;
        (void)nl_local_4;
        nl_type_11 nl_loan_result_25;
        {
            uint8_t *const nl_local_5 = &nl_local_2.f0;
            (void)nl_local_5;
            const uint8_t *const nl_actual_27_0 = nl_local_4;
            uint8_t *const nl_actual_27_1 = nl_local_5;
            nl_type_10 nl_result_30 = {.tag = 1};
            const nl_type_10 nl_actual_27_2 = nl_result_30;
            const nl_type_11 nl_actual_27_3 = nl_local_3;
            const nl_type_11 nl_call_27 = nl_fn_11(nl_actual_27_0, nl_actual_27_1, nl_actual_27_2, nl_actual_27_3);
            nl_loan_result_25 = nl_call_27;
        }
        nl_loan_result_23 = nl_loan_result_25;
    }
    const nl_type_11 nl_local_12 = nl_loan_result_23;
    (void)nl_local_12;
    const uint8_t nl_int_36_0 = nl_local_12.f0;
    const uint8_t nl_int_36_1 = 23;
    const _Bool nl_binary_36 = (_Bool)((uintmax_t)nl_int_36_0 == (uintmax_t)nl_int_36_1);
    if (!(nl_binary_36)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_41_0 = nl_local_12.f1;
    const uint8_t nl_int_41_1 = 13;
    const _Bool nl_binary_41 = (_Bool)((uintmax_t)nl_int_41_0 == (uintmax_t)nl_int_41_1);
    if (!(nl_binary_41)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_46_0 = nl_local_2.f0;
    const uint8_t nl_int_46_1 = 33;
    const _Bool nl_binary_46 = (_Bool)((uintmax_t)nl_int_46_0 == (uintmax_t)nl_int_46_1);
    if (!(nl_binary_46)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_51_0 = nl_local_2.f1;
    const uint8_t nl_int_51_1 = 27;
    const _Bool nl_binary_51 = (_Bool)((uintmax_t)nl_int_51_0 == (uintmax_t)nl_int_51_1);
    if (!(nl_binary_51)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_member_56 = 23;
    const uint8_t nl_member_58 = 27;
    const nl_type_11 nl_product_54 = { .f0 = nl_member_56, .f1 = nl_member_58, };
    nl_type_11 nl_local_13 = nl_product_54;
    (void)nl_local_13;
    nl_type_11 nl_loan_result_61;
    {
        const uint8_t *const nl_local_14 = &nl_local_1.f0;
        (void)nl_local_14;
        nl_type_11 nl_loan_result_63;
        {
            uint8_t *const nl_local_15 = &nl_local_13.f0;
            (void)nl_local_15;
            const uint8_t *const nl_actual_65_0 = nl_local_14;
            uint8_t *const nl_actual_65_1 = nl_local_15;
            nl_type_10 nl_result_68 = {.tag = 2};
            const nl_type_10 nl_actual_65_2 = nl_result_68;
            const nl_type_11 nl_actual_65_3 = nl_local_3;
            const nl_type_11 nl_call_65 = nl_fn_11(nl_actual_65_0, nl_actual_65_1, nl_actual_65_2, nl_actual_65_3);
            nl_loan_result_63 = nl_call_65;
        }
        nl_loan_result_61 = nl_loan_result_63;
    }
    const nl_type_11 nl_local_22 = nl_loan_result_61;
    (void)nl_local_22;
    const uint8_t nl_int_74_0 = nl_local_22.f0;
    const uint8_t nl_int_74_1 = 41;
    const _Bool nl_binary_74 = (_Bool)((uintmax_t)nl_int_74_0 == (uintmax_t)nl_int_74_1);
    if (!(nl_binary_74)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_79_0 = nl_local_22.f1;
    const uint8_t nl_int_79_1 = 13;
    const _Bool nl_binary_79 = (_Bool)((uintmax_t)nl_int_79_0 == (uintmax_t)nl_int_79_1);
    if (!(nl_binary_79)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_84_0 = nl_local_13.f0;
    const uint8_t nl_int_84_1 = 37;
    const _Bool nl_binary_84 = (_Bool)((uintmax_t)nl_int_84_0 == (uintmax_t)nl_int_84_1);
    if (!(nl_binary_84)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_89_0 = nl_local_13.f1;
    const uint8_t nl_int_89_1 = 27;
    const _Bool nl_binary_89 = (_Bool)((uintmax_t)nl_int_89_0 == (uintmax_t)nl_int_89_1);
    if (!(nl_binary_89)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_94_0 = nl_local_2.f0;
    const uint8_t nl_int_94_1 = 33;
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
