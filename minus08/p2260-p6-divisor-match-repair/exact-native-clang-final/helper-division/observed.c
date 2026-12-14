#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_fn_11(void);
static void nl_fn_10(void);

static size_t nl_fn_11(void)
{
    const size_t nl_local_1 = ((size_t)UINTMAX_C(37));
    (void)nl_local_1;
    const size_t nl_binary_7 = nl_local_1 * ((size_t)UINTMAX_C(29));
    const size_t nl_local_2 = nl_binary_7;
    (void)nl_local_2;
    const size_t nl_local_3 = ((size_t)UINTMAX_C(31));
    (void)nl_local_3;
    const size_t nl_binary_15 = nl_local_2 / nl_local_3;
    return nl_binary_15;
}

static void nl_fn_10(void)
{
    const size_t nl_call_2 = nl_fn_11();
    const size_t nl_local_4 = nl_call_2;
    if (nl_local_4 != 34) abort();
    (void)nl_local_4;
    const size_t nl_local_5 = nl_local_4;
    if (nl_local_5 != 34) abort();
    (void)nl_local_5;
    (void)nl_local_5;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
