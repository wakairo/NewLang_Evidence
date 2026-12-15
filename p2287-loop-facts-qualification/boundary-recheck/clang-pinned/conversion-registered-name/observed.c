#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
static uint8_t nl_fn_11(const uint8_t nl_local_2);
static void nl_fn_10(void);

static uint8_t nl_fn_11(const uint8_t nl_local_2)
{
    (void)nl_local_2;
    const uint8_t nl_int_4_0 = nl_local_2;
    const uint8_t nl_int_4_1 = 0;
    const uint8_t nl_binary_4 = (uint8_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
    return nl_binary_4;
}

static void nl_fn_10(void)
{
    const uint8_t nl_local_1 = 13;
    (void)nl_local_1;
    const uint8_t nl_actual_5_0 = nl_local_1;
    const uint8_t nl_call_5 = nl_fn_11(nl_actual_5_0);
    const uint8_t nl_local_3 = nl_call_5;
    if (nl_local_3 != 13) abort();
    (void)nl_local_3;
    (void)nl_local_3;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
