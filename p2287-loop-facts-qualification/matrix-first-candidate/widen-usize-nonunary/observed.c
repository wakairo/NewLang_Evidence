#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_fn_10(const uint8_t nl_local_1, const _Bool nl_local_2);
static void nl_fn_11(void);

static size_t nl_fn_10(const uint8_t nl_local_1, const _Bool nl_local_2)
{
    (void)nl_local_1;
    (void)nl_local_2;
    return ((size_t)(nl_local_1));
}

static void nl_fn_11(void)
{
    const uint8_t nl_actual_2_0 = 229;
    const uint8_t nl_int_6_0 = 2;
    const uint8_t nl_int_6_1 = 2;
    const _Bool nl_binary_6 = (_Bool)((uintmax_t)nl_int_6_0 == (uintmax_t)nl_int_6_1);
    const _Bool nl_actual_2_1 = nl_binary_6;
    const size_t nl_call_2 = nl_fn_10(nl_actual_2_0, nl_actual_2_1);
    const size_t nl_local_3 = nl_call_2;
    if (nl_local_3 != 229) abort();
    (void)nl_local_3;
    (void)nl_local_3;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
