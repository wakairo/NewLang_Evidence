#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
_Static_assert(UINT16_MAX == 65535 && sizeof(uint16_t) == 2 && _Alignof(uint16_t) == 2, "NewLang requires the checked u16 target layout");
#include <stddef.h>
typedef struct { uint16_t f0; uint8_t f1; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 4 && _Alignof(nl_type_11) == 2, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 2, "NewLang nominal field layout");
static uint16_t nl_fn_12(uint16_t *const nl_local_7, const uint8_t nl_local_8, const uint16_t nl_local_9);
static nl_type_11 nl_fn_11(nl_type_11 nl_local_2, const uint8_t nl_local_3, const uint16_t nl_local_4, const nl_type_11 nl_local_5);
static void nl_fn_10(void);

static uint16_t nl_fn_12(uint16_t *const nl_local_7, const uint8_t nl_local_8, const uint16_t nl_local_9)
{
    (void)nl_local_7;
    (void)nl_local_8;
    (void)nl_local_9;
    (void)nl_local_8;
    const uint16_t nl_incoming_4 = nl_local_9;
    const uint16_t nl_replace_old_4 = *nl_local_7;
    *nl_local_7 = nl_incoming_4;
    const uint16_t nl_local_10 = nl_replace_old_4;
    (void)nl_local_10;
    return nl_local_10;
}

static nl_type_11 nl_fn_11(nl_type_11 nl_local_2, const uint8_t nl_local_3, const uint16_t nl_local_4, const nl_type_11 nl_local_5)
{
    (void)nl_local_2;
    (void)nl_local_3;
    (void)nl_local_4;
    (void)nl_local_5;
    uint16_t nl_loan_result_2;
    {
        uint16_t *const nl_local_6 = &nl_local_2.f0;
        (void)nl_local_6;
        uint16_t *const nl_actual_4_0 = nl_local_6;
        const uint8_t nl_actual_4_1 = nl_local_3;
        const uint16_t nl_actual_4_2 = nl_local_4;
        const uint16_t nl_call_4 = nl_fn_12(nl_actual_4_0, nl_actual_4_1, nl_actual_4_2);
        nl_loan_result_2 = nl_call_4;
    }
    const uint16_t nl_local_11 = nl_loan_result_2;
    (void)nl_local_11;
    const uint16_t nl_local_12 = nl_local_2.f0;
    (void)nl_local_12;
    const uint16_t nl_local_13 = nl_local_5.f0;
    (void)nl_local_13;
    const uint8_t nl_local_14 = nl_local_5.f1;
    (void)nl_local_14;
    const uint8_t nl_member_21 = nl_local_14;
    const uint16_t nl_member_23 = nl_local_11;
    const nl_type_11 nl_product_19 = { .f1 = nl_member_21, .f0 = nl_member_23, };
    return nl_product_19;
}

static void nl_fn_10(void)
{
    const uint8_t nl_member_4 = 211;
    const uint16_t nl_member_6 = ((uint16_t)UINT16_C(300));
    const nl_type_11 nl_product_2 = { .f1 = nl_member_4, .f0 = nl_member_6, };
    const nl_type_11 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const nl_type_11 nl_actual_9_0 = nl_local_1;
    const uint8_t nl_actual_9_1 = 27;
    const uint16_t nl_actual_9_2 = ((uint16_t)UINT16_C(513));
    const nl_type_11 nl_actual_9_3 = nl_local_1;
    const nl_type_11 nl_call_9 = nl_fn_11(nl_actual_9_0, nl_actual_9_1, nl_actual_9_2, nl_actual_9_3);
    const nl_type_11 nl_local_15 = nl_call_9;
    (void)nl_local_15;
    const uint16_t nl_local_16 = nl_local_15.f0;
    (void)nl_local_16;
    const uint16_t nl_local_17 = nl_local_1.f0;
    (void)nl_local_17;
    const uint8_t nl_local_18 = nl_local_15.f1;
    (void)nl_local_18;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
