#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
_Static_assert(UINT16_MAX == 65535 && sizeof(uint16_t) == 2 && _Alignof(uint16_t) == 2, "NewLang requires the checked u16 target layout");
static uint16_t nl_fn_10(const uint8_t nl_local_1, const _Bool nl_local_2);
static void nl_fn_11(void);

static uint16_t nl_fn_10(const uint8_t nl_local_1, const _Bool nl_local_2)
{
    (void)nl_local_1;
    (void)nl_local_2;
    const uint16_t nl_local_3 = ((uint16_t)(nl_local_1));
    (void)nl_local_3;
    return nl_local_3;
}

static void nl_fn_11(void)
{
    const uint8_t nl_actual_2_0 = 251;
    const uint8_t nl_int_6_0 = 1;
    const uint8_t nl_int_6_1 = 1;
    const _Bool nl_binary_6 = (_Bool)((uintmax_t)nl_int_6_0 == (uintmax_t)nl_int_6_1);
    const _Bool nl_actual_2_1 = nl_binary_6;
    const uint16_t nl_call_2 = nl_fn_10(nl_actual_2_0, nl_actual_2_1);
    const uint16_t nl_local_4 = nl_call_2;
    if (nl_local_4 != 251) abort();
    (void)nl_local_4;
    (void)nl_local_4;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
