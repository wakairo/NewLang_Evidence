#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
typedef struct { uint8_t elements[2]; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1, "NewLang Array target layout");
static nl_type_10 nl_fn_11(const nl_type_10 nl_local_2);
static void nl_fn_10(void);

static nl_type_10 nl_fn_11(const nl_type_10 nl_local_2)
{
    (void)nl_local_2;
    return nl_local_2;
}

static void nl_fn_10(void)
{
    const uint8_t nl_element_3 = 72;
    const uint8_t nl_element_4 = 203;
    const nl_type_10 nl_array_2 = { .elements = { nl_element_3, nl_element_4, } };
    const nl_type_10 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    const nl_type_10 nl_actual_7_0 = nl_local_1;
    const nl_type_10 nl_call_7 = nl_fn_11(nl_actual_7_0);
    const nl_type_10 nl_local_3 = nl_call_7;
    (void)nl_local_3;
    (void)nl_local_3;
    (void)nl_local_1;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
