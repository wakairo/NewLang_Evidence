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
static uint8_t nl_fn_11(uint8_t *const nl_local_4, const nl_type_10 nl_local_5, const nl_type_11 nl_local_6);
static void nl_fn_10(void);

static uint8_t nl_fn_11(uint8_t *const nl_local_4, const nl_type_10 nl_local_5, const nl_type_11 nl_local_6)
{
    (void)nl_local_4;
    (void)nl_local_5;
    (void)nl_local_6;
    const nl_type_10 nl_matched_1_3 = nl_local_5;
    uint8_t nl_match_value_1_3;
    switch (nl_matched_1_3.tag) {
    case 1: {
        const uint8_t nl_incoming_2 = nl_local_6.f0;
        const uint8_t nl_replace_old_2 = *nl_local_4;
        *nl_local_4 = nl_incoming_2;
        const uint8_t nl_local_7 = nl_replace_old_2;
        (void)nl_local_7;
        nl_match_value_1_3 = nl_local_7;
        break;
    }
    case 2: {
        const uint8_t nl_incoming_2 = nl_local_6.f1;
        const uint8_t nl_replace_old_2 = *nl_local_4;
        *nl_local_4 = nl_incoming_2;
        const uint8_t nl_local_7 = nl_replace_old_2;
        (void)nl_local_7;
        nl_match_value_1_3 = nl_local_7;
        break;
    }
    default: abort();
    }
    const uint8_t nl_local_7 = nl_match_value_1_3;
    (void)nl_local_7;
    return nl_local_7;
}

static void nl_fn_10(void)
{
    const uint8_t nl_member_4 = 23;
    const uint8_t nl_member_6 = 27;
    const nl_type_11 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    nl_type_11 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const uint8_t nl_member_11 = 33;
    const uint8_t nl_member_13 = 37;
    const nl_type_11 nl_product_9 = { .f0 = nl_member_11, .f1 = nl_member_13, };
    const nl_type_11 nl_local_2 = nl_product_9;
    (void)nl_local_2;
    uint8_t nl_loan_result_16;
    {
        uint8_t *const nl_local_3 = &nl_local_1.f0;
        (void)nl_local_3;
        uint8_t *const nl_actual_18_0 = nl_local_3;
        nl_type_10 nl_result_20 = {.tag = 2};
        const nl_type_10 nl_actual_18_1 = nl_result_20;
        const nl_type_11 nl_actual_18_2 = nl_local_2;
        const uint8_t nl_call_18 = nl_fn_11(nl_actual_18_0, nl_actual_18_1, nl_actual_18_2);
        nl_loan_result_16 = nl_call_18;
    }
    const uint8_t nl_local_8 = nl_loan_result_16;
    (void)nl_local_8;
    const uint8_t nl_int_26_0 = nl_local_8;
    const uint8_t nl_int_26_1 = 23;
    const _Bool nl_binary_26 = (_Bool)((uintmax_t)nl_int_26_0 == (uintmax_t)nl_int_26_1);
    if (!(nl_binary_26)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_31_0 = nl_local_1.f0;
    const uint8_t nl_int_31_1 = 37;
    const _Bool nl_binary_31 = (_Bool)((uintmax_t)nl_int_31_0 == (uintmax_t)nl_int_31_1);
    if (!(nl_binary_31)) {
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
