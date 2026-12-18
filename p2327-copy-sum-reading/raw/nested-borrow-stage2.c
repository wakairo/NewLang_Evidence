#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
typedef struct { uint8_t f0; uint8_t f1; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 2 && _Alignof(nl_type_12) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 1, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { nl_type_12 variant_2; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 3 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_2) == 1 && sizeof(nl_type_12) == 2 && _Alignof(nl_type_12) == 1, "NewLang payload target layout");
typedef struct { uint8_t tag; union { nl_type_10 variant_2; }; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 4 && _Alignof(nl_type_11) == 1 && offsetof(nl_type_11, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_11, variant_2) == 1 && sizeof(nl_type_10) == 3 && _Alignof(nl_type_10) == 1, "NewLang payload target layout");
static uint8_t nl_fn_12(const nl_type_11 nl_local_8);
static uint8_t nl_fn_13(nl_type_11 nl_local_2);
static nl_type_11 nl_fn_10(nl_type_11 nl_local_21);
static void nl_fn_11(void);

static uint8_t nl_fn_12(const nl_type_11 nl_local_8)
{
    (void)nl_local_8;
    uint8_t nl_loan_result_2;
    {
        const nl_type_11 *const nl_local_9 = &nl_local_8;
        (void)nl_local_9;
        const nl_type_11 *const nl_matched_2_5 = nl_local_9;
        uint8_t nl_match_value_2_5;
        switch (nl_matched_2_5->tag) {
        case 1: {
            nl_match_value_2_5 = 0;
            break;
        }
        case 2: {
            const nl_type_10 *const nl_local_10 = &nl_matched_2_5->variant_2;
            (void)nl_local_10;
            const nl_type_10 *const nl_matched_3_3 = nl_local_10;
            uint8_t nl_match_value_3_3;
            switch (nl_matched_3_3->tag) {
            case 1: {
                nl_match_value_3_3 = 1;
                break;
            }
            case 2: {
                const nl_type_12 *const nl_local_11 = &nl_matched_3_3->variant_2;
                (void)nl_local_11;
                const nl_type_12 nl_read_3 = *nl_local_11;
                const nl_type_12 nl_local_12 = nl_read_3;
                (void)nl_local_12;
                nl_match_value_3_3 = nl_local_12.f1;
                break;
            }
            default: abort();
            }
            nl_match_value_2_5 = nl_match_value_3_3;
            break;
        }
        default: abort();
        }
        nl_loan_result_2 = nl_match_value_2_5;
    }
    return nl_loan_result_2;
}

static uint8_t nl_fn_13(nl_type_11 nl_local_2)
{
    (void)nl_local_2;
    uint8_t nl_loan_result_2;
    {
        nl_type_11 *const nl_local_3 = &nl_local_2;
        (void)nl_local_3;
        nl_type_11 *const nl_matched_2_5 = nl_local_3;
        uint8_t nl_match_value_2_5;
        switch (nl_matched_2_5->tag) {
        case 1: {
            nl_match_value_2_5 = 0;
            break;
        }
        case 2: {
            nl_type_10 *const nl_local_4 = &nl_matched_2_5->variant_2;
            (void)nl_local_4;
            nl_type_10 *const nl_matched_3_3 = nl_local_4;
            uint8_t nl_match_value_3_3;
            switch (nl_matched_3_3->tag) {
            case 1: {
                nl_match_value_3_3 = 1;
                break;
            }
            case 2: {
                nl_type_12 *const nl_local_5 = &nl_matched_3_3->variant_2;
                (void)nl_local_5;
                const uint8_t nl_member_6 = 6;
                const uint8_t nl_member_8 = 7;
                const nl_type_12 nl_product_4 = { .f0 = nl_member_6, .f1 = nl_member_8, };
                const nl_type_12 nl_incoming_2 = nl_product_4;
                const nl_type_12 nl_replace_old_2 = *nl_local_5;
                *nl_local_5 = nl_incoming_2;
                const nl_type_12 nl_local_6 = nl_replace_old_2;
                (void)nl_local_6;
                nl_match_value_3_3 = nl_local_6.f0;
                break;
            }
            default: abort();
            }
            nl_match_value_2_5 = nl_match_value_3_3;
            break;
        }
        default: abort();
        }
        nl_loan_result_2 = nl_match_value_2_5;
    }
    const uint8_t nl_local_7 = nl_loan_result_2;
    (void)nl_local_7;
    const nl_type_11 nl_actual_22_0 = nl_local_2;
    const uint8_t nl_call_22 = nl_fn_12(nl_actual_22_0);
    const uint8_t nl_local_13 = nl_call_22;
    (void)nl_local_13;
    const uint8_t nl_int_28_0 = nl_local_13;
    const uint8_t nl_int_28_1 = 7;
    const _Bool nl_binary_28 = (_Bool)((uintmax_t)nl_int_28_0 == (uintmax_t)nl_int_28_1);
    if (!(nl_binary_28)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return nl_local_7;
}

static nl_type_11 nl_fn_10(nl_type_11 nl_local_21)
{
    (void)nl_local_21;
    nl_type_11 nl_loan_result_2;
    {
        nl_type_11 *const nl_local_22 = &nl_local_21;
        (void)nl_local_22;
        nl_type_11 *const nl_matched_2_5 = nl_local_22;
        nl_type_11 nl_match_value_2_5;
        switch (nl_matched_2_5->tag) {
        case 1: {
            nl_type_11 nl_result_2 = {.tag = 1};
            nl_match_value_2_5 = nl_result_2;
            break;
        }
        case 2: {
            nl_type_11 nl_result_4 = {.tag = 1};
            const nl_type_11 nl_incoming_2 = nl_result_4;
            const nl_type_11 nl_replace_old_2 = *nl_local_22;
            *nl_local_22 = nl_incoming_2;
            nl_match_value_2_5 = nl_replace_old_2;
            break;
        }
        default: abort();
        }
        nl_loan_result_2 = nl_match_value_2_5;
    }
    return nl_loan_result_2;
}

static void nl_fn_11(void)
{
    const uint8_t nl_member_4 = 3;
    const uint8_t nl_member_6 = 4;
    const nl_type_12 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    nl_type_10 nl_result_7 = {.tag = 2, .variant_2 = nl_product_2};
    nl_type_11 nl_result_8 = {.tag = 2, .variant_2 = nl_result_7};
    const nl_type_11 nl_local_1 = nl_result_8;
    (void)nl_local_1;
    const nl_type_11 nl_actual_11_0 = nl_local_1;
    const uint8_t nl_call_11 = nl_fn_13(nl_actual_11_0);
    const uint8_t nl_local_14 = nl_call_11;
    (void)nl_local_14;
    const nl_type_11 nl_actual_15_0 = nl_local_1;
    const uint8_t nl_call_15 = nl_fn_12(nl_actual_15_0);
    const uint8_t nl_local_20 = nl_call_15;
    (void)nl_local_20;
    const nl_type_11 nl_actual_19_0 = nl_local_1;
    const nl_type_11 nl_call_19 = nl_fn_10(nl_actual_19_0);
    const nl_type_11 nl_local_23 = nl_call_19;
    (void)nl_local_23;
    const nl_type_11 nl_actual_23_0 = nl_local_23;
    const uint8_t nl_call_23 = nl_fn_12(nl_actual_23_0);
    const uint8_t nl_local_29 = nl_call_23;
    (void)nl_local_29;
    const uint8_t nl_int_29_0 = nl_local_14;
    const uint8_t nl_int_29_1 = 3;
    const _Bool nl_binary_29 = (_Bool)((uintmax_t)nl_int_29_0 == (uintmax_t)nl_int_29_1);
    if (!(nl_binary_29)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_34_0 = nl_local_20;
    const uint8_t nl_int_34_1 = 4;
    const _Bool nl_binary_34 = (_Bool)((uintmax_t)nl_int_34_0 == (uintmax_t)nl_int_34_1);
    if (!(nl_binary_34)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_39_0 = nl_local_29;
    const uint8_t nl_int_39_1 = 4;
    const _Bool nl_binary_39 = (_Bool)((uintmax_t)nl_int_39_0 == (uintmax_t)nl_int_39_1);
    if (!(nl_binary_39)) {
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
