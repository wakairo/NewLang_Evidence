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
static uint8_t nl_fn_11(nl_type_10 nl_local_1);
static void nl_fn_10(void);

static uint8_t nl_fn_11(nl_type_10 nl_local_1)
{
    (void)nl_local_1;
    uint8_t nl_loan_result_2;
    {
        nl_type_10 *const nl_local_2 = &nl_local_1;
        (void)nl_local_2;
        nl_type_10 *const nl_matched_2_5 = nl_local_2;
        uint8_t nl_match_value_2_5;
        switch (nl_matched_2_5->tag) {
        case 1: {
            nl_match_value_2_5 = 0;
            break;
        }
        case 2: {
            nl_type_11 *const nl_local_3 = &nl_matched_2_5->variant_2;
            (void)nl_local_3;
            const nl_type_11 nl_read_3 = *nl_local_3;
            const nl_type_11 nl_local_4 = nl_read_3;
            (void)nl_local_4;
            const uint8_t nl_int_8_0 = nl_local_4.f0;
            const uint8_t nl_int_8_1 = 2;
            const _Bool nl_binary_8 = (_Bool)((uintmax_t)nl_int_8_0 == (uintmax_t)nl_int_8_1);
            if (!(nl_binary_8)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            nl_type_10 *const nl_matched_3_12 = nl_local_2;
            switch (nl_matched_3_12->tag) {
            case 1: {
                break;
            }
            case 3: {
                break;
            }
            case 2: {
                nl_type_11 *const nl_local_5 = &nl_matched_3_12->variant_2;
                (void)nl_local_5;
                const uint8_t nl_member_6 = 8;
                const nl_type_11 nl_product_4 = { .f0 = nl_member_6, };
                const nl_type_11 nl_incoming_2 = nl_product_4;
                *nl_local_5 = nl_incoming_2;
                break;
            }
            default: abort();
            }
            const nl_type_11 nl_read_23 = *nl_local_3;
            const nl_type_11 nl_local_6 = nl_read_23;
            (void)nl_local_6;
            nl_match_value_2_5 = nl_local_6.f0;
            break;
        }
        case 3: {
            nl_match_value_2_5 = 1;
            break;
        }
        default: abort();
        }
        nl_loan_result_2 = nl_match_value_2_5;
    }
    return nl_loan_result_2;
}

static void nl_fn_10(void)
{
    const uint8_t nl_member_5 = 2;
    const nl_type_11 nl_product_3 = { .f0 = nl_member_5, };
    nl_type_10 nl_result_6 = {.tag = 2, .variant_2 = nl_product_3};
    const nl_type_10 nl_actual_2_0 = nl_result_6;
    const uint8_t nl_call_2 = nl_fn_11(nl_actual_2_0);
    const uint8_t nl_local_7 = nl_call_2;
    (void)nl_local_7;
    const uint8_t nl_int_11_0 = nl_local_7;
    const uint8_t nl_int_11_1 = 8;
    const _Bool nl_binary_11 = (_Bool)((uintmax_t)nl_int_11_0 == (uintmax_t)nl_int_11_1);
    if (!(nl_binary_11)) {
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
