#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
typedef struct { uint8_t f0; uint8_t f1; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 1, "NewLang nominal field layout");
static uint8_t nl_fn_12(const uint8_t nl_local_4);
static nl_type_10 nl_fn_11(const uint8_t nl_local_2, const uint8_t nl_local_3);
static uint8_t nl_fn_13(const nl_type_10 nl_local_15, const nl_type_10 nl_local_16);
static void nl_fn_10(void);

static uint8_t nl_fn_12(const uint8_t nl_local_4)
{
    (void)nl_local_4;
    const uint8_t nl_local_5 = nl_local_4;
    (void)nl_local_5;
    return nl_local_5;
}

static nl_type_10 nl_fn_11(const uint8_t nl_local_2, const uint8_t nl_local_3)
{
    (void)nl_local_2;
    (void)nl_local_3;
    const uint8_t nl_actual_3_0 = nl_local_3;
    const uint8_t nl_call_3 = nl_fn_12(nl_actual_3_0);
    const uint8_t nl_member_5 = nl_call_3;
    const uint8_t nl_actual_6_0 = nl_local_2;
    const uint8_t nl_call_6 = nl_fn_12(nl_actual_6_0);
    const uint8_t nl_member_8 = nl_call_6;
    const nl_type_10 nl_product_2 = { .f1 = nl_member_5, .f0 = nl_member_8, };
    return nl_product_2;
}

static uint8_t nl_fn_13(const nl_type_10 nl_local_15, const nl_type_10 nl_local_16)
{
    (void)nl_local_15;
    (void)nl_local_16;
    const nl_type_10 nl_pattern_3 = nl_local_15;
    const uint8_t nl_local_17 = nl_pattern_3.f0;
    (void)nl_local_17;
    const uint8_t nl_local_18 = nl_pattern_3.f1;
    (void)nl_local_18;
    const uint8_t nl_local_19 = nl_local_16.f0;
    (void)nl_local_19;
    return nl_local_19;
}

static void nl_fn_10(void)
{
    const uint8_t nl_member_4 = 23;
    const uint8_t nl_member_6 = 199;
    const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    const nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const uint8_t nl_actual_9_0 = 173;
    const uint8_t nl_actual_9_1 = 61;
    const nl_type_10 nl_call_9 = nl_fn_11(nl_actual_9_0, nl_actual_9_1);
    const nl_type_10 nl_local_8 = nl_call_9;
    (void)nl_local_8;
    const uint8_t nl_actual_15_0 = 89;
    const uint8_t nl_actual_15_1 = 149;
    const nl_type_10 nl_call_15 = nl_fn_11(nl_actual_15_0, nl_actual_15_1);
    const nl_type_10 nl_actual_14_0 = nl_call_15;
    const nl_type_10 nl_actual_14_1 = nl_local_8;
    const uint8_t nl_call_14 = nl_fn_13(nl_actual_14_0, nl_actual_14_1);
    const uint8_t nl_local_20 = nl_call_14;
    (void)nl_local_20;
    const uint8_t nl_local_21 = nl_local_1.f0;
    (void)nl_local_21;
    const uint8_t nl_local_22 = nl_local_8.f1;
    (void)nl_local_22;
    const uint8_t nl_local_23 = nl_local_20;
    (void)nl_local_23;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
