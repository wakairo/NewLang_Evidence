#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
typedef struct { uint8_t f0; uint8_t f1; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 1, "NewLang nominal field layout");
static uint8_t nl_fn_11(uint8_t *const nl_local_3, const uint8_t nl_local_4, uint8_t *const nl_local_5, const uint8_t nl_local_6);
static void nl_fn_10(void);

static uint8_t nl_fn_11(uint8_t *const nl_local_3, const uint8_t nl_local_4, uint8_t *const nl_local_5, const uint8_t nl_local_6)
{
    (void)nl_local_3;
    (void)nl_local_4;
    (void)nl_local_5;
    (void)nl_local_6;
    const uint8_t nl_incoming_2 = nl_local_4;
    const uint8_t nl_replace_old_2 = *nl_local_3;
    *nl_local_3 = nl_incoming_2;
    const uint8_t nl_local_7 = nl_replace_old_2;
    (void)nl_local_7;
    const uint8_t nl_incoming_7 = nl_local_6;
    const uint8_t nl_replace_old_7 = *nl_local_5;
    *nl_local_5 = nl_incoming_7;
    const uint8_t nl_local_8 = nl_replace_old_7;
    (void)nl_local_8;
    return nl_local_8;
}

static void nl_fn_10(void)
{
    const uint8_t nl_member_4 = 211;
    const uint8_t nl_member_6 = 61;
    const nl_type_10 nl_product_2 = { .f1 = nl_member_4, .f0 = nl_member_6, };
    nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    uint8_t nl_loan_result_9;
    {
        uint8_t *const nl_local_2 = &nl_local_1.f0;
        (void)nl_local_2;
        uint8_t *const nl_actual_11_0 = nl_local_2;
        const uint8_t nl_actual_11_1 = 143;
        uint8_t *const nl_actual_11_2 = nl_local_2;
        const uint8_t nl_actual_11_3 = 19;
        const uint8_t nl_call_11 = nl_fn_11(nl_actual_11_0, nl_actual_11_1, nl_actual_11_2, nl_actual_11_3);
        nl_loan_result_9 = nl_call_11;
    }
    const uint8_t nl_local_9 = nl_loan_result_9;
    (void)nl_local_9;
    const uint8_t nl_local_10 = nl_local_1.f0;
    (void)nl_local_10;
    const uint8_t nl_local_11 = nl_local_1.f1;
    (void)nl_local_11;
    const uint8_t nl_local_12 = nl_local_9;
    (void)nl_local_12;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
