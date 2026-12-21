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
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    nl_type_10 nl_result_3 = {.tag = 2, .variant_2 = 23};
    const nl_type_10 nl_local_1 = nl_result_3;
    (void)nl_local_1;
    uint8_t nl_loan_result_6;
    {
        const nl_type_10 *const nl_local_2 = &nl_local_1;
        (void)nl_local_2;
        const nl_type_10 *const nl_matched_2_9 = nl_local_2;
        uint8_t nl_match_value_2_9;
        switch (nl_matched_2_9->tag) {
        case 1: {
            nl_match_value_2_9 = 0;
            break;
        }
        case 2: {
            const uint8_t *const nl_local_3 = &nl_matched_2_9->variant_2;
            (void)nl_local_3;
            const uint8_t nl_read_3 = *nl_local_3;
            nl_match_value_2_9 = nl_read_3;
            break;
        }
        default: abort();
        }
        nl_loan_result_6 = nl_match_value_2_9;
    }
    const uint8_t nl_local_4 = nl_loan_result_6;
    (void)nl_local_4;
    const uint8_t nl_int_17_0 = nl_local_4;
    const uint8_t nl_int_17_1 = 23;
    const _Bool nl_binary_17 = (_Bool)((uintmax_t)nl_int_17_0 == (uintmax_t)nl_int_17_1);
    if (!(nl_binary_17)) {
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
