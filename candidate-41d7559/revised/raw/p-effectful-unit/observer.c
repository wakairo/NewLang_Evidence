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
static uint8_t nl_fn_10(const uint8_t nl_local_4, const uint8_t nl_local_5);
static void nl_fn_11(void);

static uint8_t nl_fn_10(const uint8_t nl_local_4, const uint8_t nl_local_5)
{
    (void)nl_local_4;
    (void)nl_local_5;
    return nl_local_5;
}

static void nl_fn_11(void)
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
        {
            const uint8_t nl_incoming_13 = 77;
            const uint8_t nl_replace_old_13 = *nl_local_2;
            *nl_local_2 = nl_incoming_13;
        printf("field %u %u %u\n", (unsigned)nl_replace_old_13, (unsigned)*nl_local_2, (unsigned)(nl_local_2 == &nl_local_1.f0));
            const uint8_t nl_local_3 = nl_replace_old_13;
            (void)nl_local_3;
        }
        const uint8_t nl_actual_11_0 = 0;
        const uint8_t nl_incoming_19 = 171;
        const uint8_t nl_replace_old_19 = *nl_local_2;
        *nl_local_2 = nl_incoming_19;
        printf("field %u %u %u\n", (unsigned)nl_replace_old_19, (unsigned)*nl_local_2, (unsigned)(nl_local_2 == &nl_local_1.f0));
        const uint8_t nl_actual_11_1 = nl_replace_old_19;
        const uint8_t nl_call_11 = nl_fn_10(nl_actual_11_0, nl_actual_11_1);
        nl_loan_result_9 = nl_call_11;
    }
    const uint8_t nl_local_6 = nl_loan_result_9;
    (void)nl_local_6;
    const uint8_t nl_local_7 = nl_local_1.f0;
    (void)nl_local_7;
    const uint8_t nl_local_8 = nl_local_1.f1;
    (void)nl_local_8;
    const uint8_t nl_local_9 = nl_local_6;
    (void)nl_local_9;
    printf("%u %u %u\n", (unsigned)nl_local_9, (unsigned)nl_local_7, (unsigned)nl_local_8);
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
