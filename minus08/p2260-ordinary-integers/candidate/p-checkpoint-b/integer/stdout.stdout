#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
static uint8_t nl_fn_10(const uint8_t nl_local_1, const uint8_t nl_local_2);
static void nl_fn_11(void);

static uint8_t nl_fn_10(const uint8_t nl_local_1, const uint8_t nl_local_2)
{
    (void)nl_local_1;
    (void)nl_local_2;
    const uint8_t nl_int_4_0 = nl_local_1;
    const uint8_t nl_int_4_1 = nl_local_2;
    const uint8_t nl_binary_4 = (uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1;
    return nl_binary_4;
}

static void nl_fn_11(void)
{
    const uint8_t nl_actual_2_0 = ((uint8_t)UINTMAX_C(247));
    const uint8_t nl_actual_2_1 = ((uint8_t)UINTMAX_C(18));
    const uint8_t nl_call_2 = nl_fn_10(nl_actual_2_0, nl_actual_2_1);
    const uint8_t nl_local_3 = nl_call_2;
    (void)nl_local_3;
    const int64_t nl_int_9_0 = ((int64_t)(-INTMAX_C(9223372036854775807) - INTMAX_C(1)));
    const int64_t nl_int_9_1 = ((int64_t)(-INTMAX_C(0) - INTMAX_C(1)));
    const int64_t nl_binary_9 = nl_int_9_1 == -1 ? 0 : (intmax_t)nl_int_9_0 % (intmax_t)nl_int_9_1;
    const int64_t nl_local_4 = nl_binary_9;
    (void)nl_local_4;
    const uint64_t nl_int_14_0 = ((uint64_t)UINTMAX_C(18446744073709551615));
    const uint64_t nl_int_14_1 = ((uint64_t)UINTMAX_C(18446744073709551614));
    const uint64_t nl_binary_14 = (uintmax_t)nl_int_14_0 - (uintmax_t)nl_int_14_1;
    const uint64_t nl_local_5 = nl_binary_14;
    (void)nl_local_5;
    const uint8_t nl_int_19_0 = 10;
    const uint8_t nl_int_19_1 = 17;
    const uint8_t nl_binary_19 = (uintmax_t)nl_int_19_0 * (uintmax_t)nl_int_19_1;
    const uint8_t nl_local_6 = nl_binary_19;
    (void)nl_local_6;
    (void)nl_local_3;
    (void)nl_local_4;
    (void)nl_local_5;
    (void)nl_local_6;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
