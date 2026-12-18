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
typedef struct { uint8_t tag; union { nl_type_11 variant_2; nl_type_11 variant_3; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 3 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_2) == 1 && sizeof(nl_type_11) == 2 && _Alignof(nl_type_11) == 1, "NewLang payload target layout");
_Static_assert(offsetof(nl_type_10, variant_3) == 1 && sizeof(nl_type_11) == 2 && _Alignof(nl_type_11) == 1, "NewLang payload target layout");
static uint8_t nl_fn_11(const nl_type_10 nl_local_2);
static void nl_fn_10(void);

static uint8_t nl_fn_11(const nl_type_10 nl_local_2)
{
    (void)nl_local_2;
    uint8_t nl_loan_result_2;
    {
        const nl_type_10 *const nl_local_3 = &nl_local_2;
        (void)nl_local_3;
        const nl_type_10 *const nl_matched_2_5 = nl_local_3;
        uint8_t nl_match_value_2_5;
        switch (nl_matched_2_5->tag) {
        case 1: {
            nl_match_value_2_5 = 0;
            break;
        }
        case 2: {
            const nl_type_11 *const nl_local_4 = &nl_matched_2_5->variant_2;
            (void)nl_local_4;
            const nl_type_10 *const nl_local_5 = nl_local_3;
            (void)nl_local_5;
            const nl_type_10 *const nl_matched_3_6 = nl_local_5;
            uint8_t nl_match_value_3_6;
            switch (nl_matched_3_6->tag) {
            case 1: {
                nl_match_value_3_6 = 1;
                break;
            }
            case 3: {
                nl_match_value_3_6 = 2;
                break;
            }
            case 2: {
                const nl_type_11 *const nl_local_6 = &nl_matched_3_6->variant_2;
                (void)nl_local_6;
                const nl_type_11 nl_read_3 = *nl_local_6;
                const nl_type_11 nl_local_7 = nl_read_3;
                (void)nl_local_7;
                nl_match_value_3_6 = nl_local_7.f0;
                break;
            }
            default: abort();
            }
            const uint8_t nl_local_8 = nl_match_value_3_6;
            (void)nl_local_8;
            const nl_type_11 nl_read_16 = *nl_local_4;
            const nl_type_11 nl_local_9 = nl_read_16;
            (void)nl_local_9;
            const uint8_t nl_int_21_0 = nl_local_9.f0;
            const uint8_t nl_int_21_1 = nl_local_8;
            const _Bool nl_binary_21 = (_Bool)((uintmax_t)nl_int_21_0 == (uintmax_t)nl_int_21_1);
            if (!(nl_binary_21)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            const uint8_t nl_int_26_0 = nl_local_9.f1;
            const uint8_t nl_int_26_1 = 13;
            const _Bool nl_binary_26 = (_Bool)((uintmax_t)nl_int_26_0 == (uintmax_t)nl_int_26_1);
            if (!(nl_binary_26)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            nl_match_value_2_5 = nl_local_8;
            break;
        }
        case 3: {
            nl_match_value_2_5 = 3;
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
    const uint8_t nl_member_4 = 17;
    const uint8_t nl_member_6 = 13;
    const nl_type_11 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    nl_type_10 nl_result_7 = {.tag = 2, .variant_2 = nl_product_2};
    const nl_type_10 nl_local_1 = nl_result_7;
    (void)nl_local_1;
    const nl_type_10 nl_actual_10_0 = nl_local_1;
    const uint8_t nl_call_10 = nl_fn_11(nl_actual_10_0);
    const uint8_t nl_local_10 = nl_call_10;
    (void)nl_local_10;
    const uint8_t nl_int_16_0 = nl_local_10;
    const uint8_t nl_int_16_1 = 17;
    const _Bool nl_binary_16 = (_Bool)((uintmax_t)nl_int_16_0 == (uintmax_t)nl_int_16_1);
    if (!(nl_binary_16)) {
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
