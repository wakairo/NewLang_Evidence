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
    const uint8_t nl_member_4 = 39;
    const uint8_t nl_member_6 = 226;
    const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    uint8_t nl_loan_result_9;
    {
        uint8_t *const nl_local_2 = &nl_local_1.f0;
        (void)nl_local_2;
        const uint8_t nl_incoming_11 = 171;
        const uint8_t nl_replace_old_11 = *nl_local_2;
        *nl_local_2 = nl_incoming_11;
        printf("field %u %u %u\n", (unsigned)nl_replace_old_11, (unsigned)*nl_local_2, (unsigned)(nl_local_2 == &nl_local_1.f0));
        nl_loan_result_9 = nl_replace_old_11;
    }
    const uint8_t nl_local_3 = nl_loan_result_9;
    (void)nl_local_3;
    const uint8_t nl_local_4 = nl_local_1.f0;
    (void)nl_local_4;
    const uint8_t nl_local_5 = nl_local_1.f1;
    (void)nl_local_5;
    const uint8_t nl_local_6 = nl_local_3;
    (void)nl_local_6;
    uint8_t nl_local_7 = 17;
    (void)nl_local_7;
    uint8_t nl_loan_result_28;
    {
        uint8_t *const nl_local_8 = &nl_local_7;
        (void)nl_local_8;
        const uint8_t nl_incoming_30 = 73;
        const uint8_t nl_replace_old_30 = *nl_local_8;
        *nl_local_8 = nl_incoming_30;
        printf("scalar %u %u %u\n", (unsigned)nl_replace_old_30, (unsigned)*nl_local_8, (unsigned)(nl_local_8 == &nl_local_7));
        nl_loan_result_28 = nl_replace_old_30;
    }
    const uint8_t nl_local_9 = nl_loan_result_28;
    (void)nl_local_9;
    const uint8_t nl_local_10 = nl_local_7;
    (void)nl_local_10;
    (void)nl_local_9;
    (void)nl_local_10;
    printf("%u %u %u %u %u\n", (unsigned)nl_local_9, (unsigned)nl_local_10, (unsigned)nl_local_6, (unsigned)nl_local_4, (unsigned)nl_local_5);
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
