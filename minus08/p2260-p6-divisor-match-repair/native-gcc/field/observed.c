#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
typedef struct { uint16_t f0; uint8_t f1; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 4 && _Alignof(nl_type_11) == 2, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 2, "NewLang nominal field layout");
static nl_type_11 nl_fn_10(nl_type_11 nl_local_2);
static void nl_fn_11(void);

static nl_type_11 nl_fn_10(nl_type_11 nl_local_2)
{
    (void)nl_local_2;
    const uint16_t nl_int_4_0 = nl_local_2.f0;
    const uint16_t nl_int_4_1 = ((uint16_t)UINTMAX_C(1));
    const uint16_t nl_binary_4 = (uint16_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
    const uint16_t nl_local_3 = nl_binary_4;
    (void)nl_local_3;
    {
        uint16_t *const nl_local_4 = &nl_local_2.f0;
        (void)nl_local_4;
        const uint16_t nl_incoming_9 = nl_local_3;
        const uint16_t nl_replace_old_9 = *nl_local_4;
        *nl_local_4 = nl_incoming_9;
        (void)nl_replace_old_9;
    }
    return nl_local_2;
}

static void nl_fn_11(void)
{
    const uint16_t nl_member_4 = ((uint16_t)UINTMAX_C(17));
    const uint8_t nl_member_6 = 43;
    const nl_type_11 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    const nl_type_11 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const nl_type_11 nl_actual_9_0 = nl_local_1;
    const nl_type_11 nl_call_9 = nl_fn_10(nl_actual_9_0);
    const nl_type_11 nl_local_5 = nl_call_9;
    (void)nl_local_5;
    const uint16_t nl_local_6 = nl_local_5.f0;
    if (nl_local_6 != 18) abort();
    (void)nl_local_6;
    const uint8_t nl_local_7 = nl_local_5.f1;
    if (nl_local_7 != 43) abort();
    (void)nl_local_7;
    const uint16_t nl_local_8 = nl_local_1.f0;
    if (nl_local_8 != 17) abort();
    (void)nl_local_8;
    (void)nl_local_6;
    (void)nl_local_7;
    (void)nl_local_8;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
