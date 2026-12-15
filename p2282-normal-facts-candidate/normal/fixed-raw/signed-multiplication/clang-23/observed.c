#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
static int8_t nl_fn_10(const int8_t nl_local_1);
static void nl_fn_11(void);

static int8_t nl_fn_10(const int8_t nl_local_1)
{
    (void)nl_local_1;
    {
        const int8_t nl_int_5_0 = ((int8_t)(-INTMAX_C(9) - INTMAX_C(1)));
        const int8_t nl_int_5_1 = nl_local_1;
        const _Bool nl_binary_5 = (_Bool)((intmax_t)nl_int_5_0 <= (intmax_t)nl_int_5_1);
        if (nl_binary_5) {
        } else {
            return ((int8_t)UINTMAX_C(0));
        }
        const int8_t nl_int_12_0 = nl_local_1;
        const int8_t nl_int_12_1 = ((int8_t)UINTMAX_C(10));
        const _Bool nl_binary_12 = (_Bool)((intmax_t)nl_int_12_0 <= (intmax_t)nl_int_12_1);
        if (nl_binary_12) {
        } else {
            return ((int8_t)UINTMAX_C(0));
        }
    }
    const int8_t nl_int_21_0 = nl_local_1;
    const int8_t nl_int_21_1 = ((int8_t)UINTMAX_C(12));
    const int8_t nl_binary_21 = (int8_t)((intmax_t)nl_int_21_0 * (intmax_t)nl_int_21_1);
    return nl_binary_21;
}

static void nl_fn_11(void)
{
    const int8_t nl_actual_2_0 = ((int8_t)(-INTMAX_C(6) - INTMAX_C(1)));
    const int8_t nl_call_2 = nl_fn_10(nl_actual_2_0);
    const int8_t nl_local_2 = nl_call_2;
    if (nl_local_2 != -84) abort();
    (void)nl_local_2;
    (void)nl_local_2;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
