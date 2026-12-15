#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
typedef struct { uint8_t f0; uint8_t f1; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 1, "NewLang nominal field layout");
static uint8_t nl_fn_10(nl_type_10 nl_local_1, const uint8_t nl_local_2);
static void nl_fn_11(void);

static uint8_t nl_fn_10(nl_type_10 nl_local_1, const uint8_t nl_local_2)
{
    (void)nl_local_1;
    (void)nl_local_2;
    const uint8_t nl_local_3 = nl_local_1.f0;
    (void)nl_local_3;
    {
        const uint8_t nl_int_8_0 = nl_local_3;
        const uint8_t nl_int_8_1 = 250;
        const _Bool nl_binary_8 = (_Bool)((uintmax_t)nl_int_8_0 <= (uintmax_t)nl_int_8_1);
        if (nl_binary_8) {
        } else {
            return 0;
        }
    }
    {
        uint8_t *const nl_local_4 = &nl_local_1.f0;
        (void)nl_local_4;
        const uint8_t nl_incoming_17 = nl_local_2;
        const uint8_t nl_replace_old_17 = *nl_local_4;
        *nl_local_4 = nl_incoming_17;
        (void)nl_replace_old_17;
    }
    const uint8_t nl_int_25_0 = nl_local_3;
    const uint8_t nl_int_25_1 = 5;
    const uint8_t nl_binary_25 = (uint8_t)((uintmax_t)nl_int_25_0 + (uintmax_t)nl_int_25_1);
    return nl_binary_25;
}

static void nl_fn_11(void)
{
    const uint8_t nl_member_5 = 247;
    const uint8_t nl_member_7 = 12;
    const nl_type_10 nl_product_3 = { .f0 = nl_member_5, .f1 = nl_member_7, };
    const nl_type_10 nl_actual_2_0 = nl_product_3;
    const uint8_t nl_actual_2_1 = 255;
    const uint8_t nl_call_2 = nl_fn_10(nl_actual_2_0, nl_actual_2_1);
    const uint8_t nl_local_5 = nl_call_2;
    if (nl_local_5 != 252) abort();
    (void)nl_local_5;
    (void)nl_local_5;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
