#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
static uint8_t nl_fn_10(const uint8_t nl_local_1);
static void nl_fn_11(void);

static uint8_t nl_fn_10(const uint8_t nl_local_1)
{
    (void)nl_local_1;
    const uint8_t nl_local_2 = nl_local_1;
    (void)nl_local_2;
    {
        const uint8_t nl_int_8_0 = nl_local_1;
        const uint8_t nl_int_8_1 = 250;
        const _Bool nl_binary_8 = (_Bool)((uintmax_t)nl_int_8_0 <= (uintmax_t)nl_int_8_1);
        if (nl_binary_8) {
        } else {
            return 0;
        }
    }
    const uint8_t nl_int_17_0 = nl_local_2;
    const uint8_t nl_int_17_1 = 5;
    const uint8_t nl_binary_17 = (uint8_t)((uintmax_t)nl_int_17_0 + (uintmax_t)nl_int_17_1);
    return nl_binary_17;
}

static void nl_fn_11(void)
{
    const uint8_t nl_actual_2_0 = 247;
    const uint8_t nl_call_2 = nl_fn_10(nl_actual_2_0);
    const uint8_t nl_local_3 = nl_call_2;
    if (nl_local_3 != 252) abort();
    (void)nl_local_3;
    (void)nl_local_3;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
