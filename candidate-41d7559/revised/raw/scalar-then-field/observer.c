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
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    uint8_t nl_local_1 = 17;
    (void)nl_local_1;
    uint8_t nl_loan_result_5;
    {
        uint8_t *const nl_local_2 = &nl_local_1;
        (void)nl_local_2;
        const uint8_t nl_incoming_7 = 73;
        const uint8_t nl_replace_old_7 = *nl_local_2;
        *nl_local_2 = nl_incoming_7;
        printf("scalar %u %u %u\n", (unsigned)nl_replace_old_7, (unsigned)*nl_local_2, (unsigned)(nl_local_2 == &nl_local_1));
        nl_loan_result_5 = nl_replace_old_7;
    }
    const uint8_t nl_local_3 = nl_loan_result_5;
    (void)nl_local_3;
    const uint8_t nl_local_4 = nl_local_1;
    (void)nl_local_4;
    (void)nl_local_3;
    (void)nl_local_4;
    const uint8_t nl_member_21 = 39;
    const uint8_t nl_member_23 = 226;
    const nl_type_10 nl_product_19 = { .f0 = nl_member_21, .f1 = nl_member_23, };
    nl_type_10 nl_local_5 = nl_product_19;
    (void)nl_local_5;
    uint8_t nl_loan_result_26;
    {
        uint8_t *const nl_local_6 = &nl_local_5.f0;
        (void)nl_local_6;
        const uint8_t nl_incoming_28 = 171;
        const uint8_t nl_replace_old_28 = *nl_local_6;
        *nl_local_6 = nl_incoming_28;
        printf("field %u %u %u\n", (unsigned)nl_replace_old_28, (unsigned)*nl_local_6, (unsigned)(nl_local_6 == &nl_local_5.f0));
        nl_loan_result_26 = nl_replace_old_28;
    }
    const uint8_t nl_local_7 = nl_loan_result_26;
    (void)nl_local_7;
    const uint8_t nl_local_8 = nl_local_5.f0;
    (void)nl_local_8;
    const uint8_t nl_local_9 = nl_local_5.f1;
    (void)nl_local_9;
    const uint8_t nl_local_10 = nl_local_7;
    (void)nl_local_10;
    printf("%u %u %u %u %u\n", (unsigned)nl_local_3, (unsigned)nl_local_4, (unsigned)nl_local_10, (unsigned)nl_local_8, (unsigned)nl_local_9);
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
