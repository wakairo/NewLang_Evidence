#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
typedef struct { uint8_t f0; uint8_t f1; } nl_type_10;

static uint8_t nl_fn_11(const nl_type_10 nl_local_3, const nl_type_10 nl_local_4);
static void nl_fn_10(void);

static uint8_t nl_fn_11(const nl_type_10 nl_local_3, const nl_type_10 nl_local_4)
{
    (void)nl_local_3;
    (void)nl_local_4;
    const uint8_t nl_local_5 = nl_local_3.f1;
    (void)nl_local_5;
    const uint8_t nl_local_6 = nl_local_4.f0;
    (void)nl_local_6;
    return nl_local_6;
}

static void nl_fn_10(void)
{
    const uint8_t nl_member_4 = 17;
    const uint8_t nl_member_6 = 151;
    const nl_type_10 nl_product_2 = { .f1 = nl_member_4, .f0 = nl_member_6, };
    const nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const uint8_t nl_member_11 = 204;
    const uint8_t nl_member_13 = 49;
    const nl_type_10 nl_product_9 = { .f0 = nl_member_11, .f1 = nl_member_13, };
    const nl_type_10 nl_local_2 = nl_product_9;
    (void)nl_local_2;
    const nl_type_10 nl_actual_16_0 = nl_local_1;
    const nl_type_10 nl_actual_16_1 = nl_local_2;
    const uint8_t nl_call_16 = nl_fn_11(nl_actual_16_0, nl_actual_16_1);
    const uint8_t nl_local_7 = nl_call_16;
    (void)nl_local_7;
    const nl_type_10 nl_actual_21_0 = nl_local_2;
    const nl_type_10 nl_actual_21_1 = nl_local_1;
    const uint8_t nl_call_21 = nl_fn_11(nl_actual_21_0, nl_actual_21_1);
    const uint8_t nl_local_12 = nl_call_21;
    (void)nl_local_12;
    const uint8_t nl_local_13 = nl_local_1.f0;
    (void)nl_local_13;
    const uint8_t nl_local_14 = nl_local_2.f1;
    (void)nl_local_14;
    const uint8_t nl_local_15 = nl_local_7;
    (void)nl_local_15;
    const uint8_t nl_local_16 = nl_local_12;
    (void)nl_local_16;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
