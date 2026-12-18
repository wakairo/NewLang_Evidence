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
typedef struct { uint8_t tag; union { nl_type_11 variant_2; nl_type_11 variant_3; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_2) == 1 && sizeof(nl_type_11) == 1 && _Alignof(nl_type_11) == 1, "NewLang payload target layout");
_Static_assert(offsetof(nl_type_10, variant_3) == 1 && sizeof(nl_type_11) == 1 && _Alignof(nl_type_11) == 1, "NewLang payload target layout");
static nl_type_10 nl_fn_12(const uint8_t nl_local_1);
static uint8_t nl_fn_11(nl_type_10 nl_local_2);
static void nl_fn_10(void);

static nl_type_10 nl_fn_12(const uint8_t nl_local_1)
{
    (void)nl_local_1;
    const uint8_t nl_member_4 = nl_local_1;
    const nl_type_11 nl_product_2 = { .f0 = nl_member_4, };
    nl_type_10 nl_result_5 = {.tag = 2, .variant_2 = nl_product_2};
    return nl_result_5;
}

static uint8_t nl_fn_11(nl_type_10 nl_local_2)
{
    (void)nl_local_2;
    uint8_t nl_loan_result_2;
    {
        nl_type_10 *const nl_local_3 = &nl_local_2;
        (void)nl_local_3;
        nl_type_10 *const nl_matched_2_5 = nl_local_3;
        uint8_t nl_match_value_2_5;
        switch (nl_matched_2_5->tag) {
        case 1: {
            nl_match_value_2_5 = 0;
            break;
        }
        case 2: {
            nl_type_11 *const nl_local_4 = &nl_matched_2_5->variant_2;
            (void)nl_local_4;
            const uint8_t nl_member_6 = 3;
            const nl_type_11 nl_product_4 = { .f0 = nl_member_6, };
            const nl_type_11 nl_incoming_2 = nl_product_4;
            const nl_type_11 nl_replace_old_2 = *nl_local_4;
            *nl_local_4 = nl_incoming_2;
            const nl_type_11 nl_local_5 = nl_replace_old_2;
            (void)nl_local_5;
            nl_match_value_2_5 = nl_local_5.f0;
            break;
        }
        case 3: {
            nl_type_11 *const nl_local_4 = &nl_matched_2_5->variant_3;
            (void)nl_local_4;
            const nl_type_11 nl_read_3 = *nl_local_4;
            const nl_type_11 nl_local_5 = nl_read_3;
            (void)nl_local_5;
            nl_match_value_2_5 = nl_local_5.f0;
            break;
        }
        default: abort();
        }
        nl_loan_result_2 = nl_match_value_2_5;
    }
    const uint8_t nl_local_6 = nl_loan_result_2;
    (void)nl_local_6;
    nl_type_10 nl_loan_result_17;
    {
        nl_type_10 *const nl_local_7 = &nl_local_2;
        (void)nl_local_7;
        const uint8_t nl_member_23 = 4;
        const nl_type_11 nl_product_21 = { .f0 = nl_member_23, };
        nl_type_10 nl_result_24 = {.tag = 2, .variant_2 = nl_product_21};
        const nl_type_10 nl_incoming_19 = nl_result_24;
        const nl_type_10 nl_replace_old_19 = *nl_local_7;
        *nl_local_7 = nl_incoming_19;
        nl_loan_result_17 = nl_replace_old_19;
    }
    const nl_type_10 nl_local_8 = nl_loan_result_17;
    (void)nl_local_8;
    return nl_local_6;
}

static void nl_fn_10(void)
{
    const uint8_t nl_actual_3_0 = 2;
    const nl_type_10 nl_call_3 = nl_fn_12(nl_actual_3_0);
    const nl_type_10 nl_actual_2_0 = nl_call_3;
    const uint8_t nl_call_2 = nl_fn_11(nl_actual_2_0);
    const uint8_t nl_local_9 = nl_call_2;
    (void)nl_local_9;
    const uint8_t nl_int_9_0 = nl_local_9;
    const uint8_t nl_int_9_1 = 2;
    const _Bool nl_binary_9 = (_Bool)((uintmax_t)nl_int_9_0 == (uintmax_t)nl_int_9_1);
    if (!(nl_binary_9)) {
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
