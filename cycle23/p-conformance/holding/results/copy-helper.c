#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
typedef struct { uint8_t f0; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 1 && _Alignof(nl_type_11) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { nl_type_11 variant_2; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_2) == 1 && sizeof(nl_type_11) == 1 && _Alignof(nl_type_11) == 1, "NewLang payload target layout");
static nl_type_10 nl_fn_10(nl_type_10 *const nl_local_3, const nl_type_11 nl_local_4);
static uint8_t nl_fn_12(const nl_type_10 nl_local_10);
static void nl_fn_11(void);

static nl_type_10 nl_fn_10(nl_type_10 *const nl_local_3, const nl_type_11 nl_local_4)
{
    (void)nl_local_3;
    (void)nl_local_4;
    nl_type_10 nl_result_5 = {.tag = 2, .variant_2 = nl_local_4};
    const nl_type_10 nl_incoming_2 = nl_result_5;
    const nl_type_10 nl_replace_old_2 = *nl_local_3;
    *nl_local_3 = nl_incoming_2;
    return nl_replace_old_2;
}

static uint8_t nl_fn_12(const nl_type_10 nl_local_10)
{
    (void)nl_local_10;
    const nl_type_10 nl_matched_1_3 = nl_local_10;
    uint8_t nl_match_value_1_3;
    switch (nl_matched_1_3.tag) {
    case 1: {
        nl_match_value_1_3 = 0;
        break;
    }
    case 2: {
        const nl_type_11 nl_local_11 = nl_matched_1_3.variant_2;
        (void)nl_local_11;
        const nl_type_11 nl_pattern_3 = nl_local_11;
        const uint8_t nl_local_12 = nl_pattern_3.f0;
        (void)nl_local_12;
        nl_match_value_1_3 = nl_local_12;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_3;
}

static void nl_fn_11(void)
{
    nl_type_10 nl_result_2 = {.tag = 1};
    nl_type_10 nl_local_1 = nl_result_2;
    (void)nl_local_1;
    nl_type_10 nl_loan_result_5;
    {
        nl_type_10 *const nl_local_2 = &nl_local_1;
        (void)nl_local_2;
        nl_type_10 *const nl_actual_7_0 = nl_local_2;
        const uint8_t nl_member_11 = 1;
        const nl_type_11 nl_product_9 = { .f0 = nl_member_11, };
        const nl_type_11 nl_actual_7_1 = nl_product_9;
        const nl_type_10 nl_call_7 = nl_fn_10(nl_actual_7_0, nl_actual_7_1);
        nl_loan_result_5 = nl_call_7;
    }
    const nl_type_10 nl_local_5 = nl_loan_result_5;
    (void)nl_local_5;
    nl_type_10 nl_loan_result_14;
    {
        nl_type_10 *const nl_local_6 = &nl_local_1;
        (void)nl_local_6;
        nl_type_10 *const nl_actual_16_0 = nl_local_6;
        const uint8_t nl_member_20 = 2;
        const nl_type_11 nl_product_18 = { .f0 = nl_member_20, };
        const nl_type_11 nl_actual_16_1 = nl_product_18;
        const nl_type_10 nl_call_16 = nl_fn_10(nl_actual_16_0, nl_actual_16_1);
        nl_loan_result_14 = nl_call_16;
    }
    const nl_type_10 nl_local_9 = nl_loan_result_14;
    (void)nl_local_9;
    const nl_type_10 nl_actual_23_0 = nl_local_5;
    const uint8_t nl_call_23 = nl_fn_12(nl_actual_23_0);
    const uint8_t nl_local_11 = nl_call_23;
    (void)nl_local_11;
    const nl_type_10 nl_actual_27_0 = nl_local_9;
    const uint8_t nl_call_27 = nl_fn_12(nl_actual_27_0);
    const uint8_t nl_local_13 = nl_call_27;
    (void)nl_local_13;
    const nl_type_10 nl_actual_31_0 = nl_local_1;
    const uint8_t nl_call_31 = nl_fn_12(nl_actual_31_0);
    const uint8_t nl_local_15 = nl_call_31;
    (void)nl_local_15;
    const uint8_t nl_int_37_0 = nl_local_11;
    const uint8_t nl_int_37_1 = 0;
    const _Bool nl_binary_37 = (_Bool)((uintmax_t)nl_int_37_0 == (uintmax_t)nl_int_37_1);
    if (!(nl_binary_37)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_42_0 = nl_local_13;
    const uint8_t nl_int_42_1 = 1;
    const _Bool nl_binary_42 = (_Bool)((uintmax_t)nl_int_42_0 == (uintmax_t)nl_int_42_1);
    if (!(nl_binary_42)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_47_0 = nl_local_15;
    const uint8_t nl_int_47_1 = 2;
    const _Bool nl_binary_47 = (_Bool)((uintmax_t)nl_int_47_0 == (uintmax_t)nl_int_47_1);
    if (!(nl_binary_47)) {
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
