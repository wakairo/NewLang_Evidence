#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
static int16_t nl_fn_10(const int16_t nl_local_1);
static void nl_fn_11(void);

static int16_t nl_fn_10(const int16_t nl_local_1)
{
    (void)nl_local_1;
    {
        const int16_t nl_int_5_0 = ((int16_t)UINTMAX_C(32760));
        const int16_t nl_int_5_1 = nl_local_1;
        const _Bool nl_binary_5 = (_Bool)((intmax_t)nl_int_5_0 >= (intmax_t)nl_int_5_1);
        if (nl_binary_5) {
        } else {
            return ((int16_t)UINTMAX_C(0));
        }
    }
    const int16_t nl_int_14_0 = nl_local_1;
    const int16_t nl_int_14_1 = ((int16_t)(-INTMAX_C(6) - INTMAX_C(1)));
    const int16_t nl_binary_14 = (int16_t)((intmax_t)nl_int_14_0 - (intmax_t)nl_int_14_1);
    return nl_binary_14;
}

static void nl_fn_11(void)
{
    const int16_t nl_actual_2_0 = ((int16_t)UINTMAX_C(32758));
    const int16_t nl_call_2 = nl_fn_10(nl_actual_2_0);
    const int16_t nl_local_2 = nl_call_2;
    if (nl_local_2 != 32765) abort();
    (void)nl_local_2;
    (void)nl_local_2;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
