#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(sizeof(_Bool) == 1 && _Alignof(_Bool) == 1, "NewLang bool target layout");
typedef struct { uint8_t f0; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 1 && _Alignof(nl_type_10) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
static nl_type_10 nl_fn_11(const nl_type_10 nl_local_1);
static void nl_fn_10(void);

static nl_type_10 nl_fn_11(const nl_type_10 nl_local_1)
{
    (void)nl_local_1;
    return nl_local_1;
}

static void nl_fn_10(void)
{
    const uint8_t nl_member_5 = 0;
    const nl_type_10 nl_product_3 = { .f0 = nl_member_5, };
    const nl_type_10 nl_actual_2_0 = nl_product_3;
    const nl_type_10 nl_call_2 = nl_fn_11(nl_actual_2_0);
    const nl_type_10 nl_local_2 = nl_call_2;
    (void)nl_local_2;
    const nl_type_10 nl_pattern_9 = nl_local_2;
    const uint8_t nl_local_3 = nl_pattern_9.f0;
    (void)nl_local_3;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
