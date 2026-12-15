#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
static int64_t nl_fn_10(const uint64_t nl_local_1);
static void nl_fn_11(void);

static int64_t nl_fn_10(const uint64_t nl_local_1)
{
    (void)nl_local_1;
    const uint64_t nl_int_4_0 = nl_local_1;
    const uint64_t nl_int_4_1 = ((uint64_t)UINTMAX_C(9223372036854775807));
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 <= (uintmax_t)nl_int_4_1);
    int64_t nl_if_value_1_5;
    if (nl_binary_4) {
        nl_if_value_1_5 = ((int64_t)(nl_local_1));
    } else {
        nl_if_value_1_5 = ((int64_t)(-INTMAX_C(0) - INTMAX_C(1)));
    }
    return nl_if_value_1_5;
}

static void nl_fn_11(void)
{
    const uint64_t nl_actual_2_0 = ((uint64_t)UINTMAX_C(9223372036854775807));
    const int64_t nl_call_2 = nl_fn_10(nl_actual_2_0);
    const int64_t nl_local_2 = nl_call_2;
    if (nl_local_2 != 9223372036854775807) abort();
    (void)nl_local_2;
    (void)nl_local_2;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
