#include <stdio.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
typedef struct { uint8_t f0; uint8_t f1; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 1, "NewLang nominal field layout");
static nl_type_10 nl_fn_10(nl_type_10 nl_local_2, const uint8_t nl_local_3);
static void nl_fn_11(void);

static nl_type_10 nl_fn_10(nl_type_10 nl_local_2, const uint8_t nl_local_3)
{
    (void)nl_local_2;
    (void)nl_local_3;
    uint8_t nl_loan_result_2;
    {
        uint8_t *const nl_local_4 = &nl_local_2.f1;
        const uint8_t nl_incoming_4 = nl_local_3;
        const uint8_t nl_replace_old_4 = *nl_local_4;
        *nl_local_4 = nl_incoming_4;
    printf("change %ju %ju %ju\n", (uintmax_t)(1), (uintmax_t)(nl_replace_old_4), (uintmax_t)(*nl_local_4));

        const uint8_t nl_local_5 = nl_replace_old_4;
        (void)nl_local_5;
        nl_loan_result_2 = nl_local_5;
    }
    const uint8_t nl_local_6 = nl_loan_result_2;
    (void)nl_local_6;
    const uint8_t nl_local_7 = nl_local_6;
    (void)nl_local_7;

    printf("post %ju %ju %ju %ju\n", (uintmax_t)(nl_local_2.f0), (uintmax_t)(nl_local_2.f1), (uintmax_t)(nl_local_6), (uintmax_t)(nl_local_7));
    return nl_local_2;
}

static void nl_fn_11(void)
{
    const uint8_t nl_member_4 = 194;
    const uint8_t nl_member_6 = 71;
    const nl_type_10 nl_product_2 = { .f1 = nl_member_4, .f0 = nl_member_6, };
    const nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const nl_type_10 nl_actual_9_0 = nl_local_1;
    const uint8_t nl_actual_9_1 = 203;
    const nl_type_10 nl_call_9 = nl_fn_10(nl_actual_9_0, nl_actual_9_1);
    const nl_type_10 nl_local_8 = nl_call_9;
    (void)nl_local_8;
    const nl_type_10 nl_pattern_15 = nl_local_8;
    const uint8_t nl_local_9 = nl_pattern_15.f1;
    (void)nl_local_9;
    const uint8_t nl_local_10 = nl_pattern_15.f0;
    (void)nl_local_10;
    const uint8_t nl_local_11 = nl_local_1.f1;
    (void)nl_local_11;
    const uint8_t nl_local_12 = nl_local_1.f0;
    (void)nl_local_12;

    printf("caller %ju %ju %ju %ju %ju\n", (uintmax_t)(nl_local_9), (uintmax_t)(nl_local_10), (uintmax_t)(nl_local_11), (uintmax_t)(nl_local_12), (uintmax_t)(&nl_local_1 != &nl_local_8));
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
