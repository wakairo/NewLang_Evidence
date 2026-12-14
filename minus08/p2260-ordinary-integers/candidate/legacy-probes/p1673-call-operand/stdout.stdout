#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_fn_10(void);
static void nl_fn_11(void);

static size_t nl_fn_10(void)
{
    return ((size_t)UINTMAX_C(7));
}

static void nl_fn_11(void)
{
    const size_t nl_local_1 = ((size_t)UINTMAX_C(23));
    (void)nl_local_1;
    const size_t nl_int_7_0 = nl_local_1;
    const size_t nl_call_6 = nl_fn_10();
    const size_t nl_int_7_1 = nl_call_6;
    const size_t nl_binary_7 = (size_t)((uintmax_t)nl_int_7_0 * (uintmax_t)nl_int_7_1);
    const size_t nl_local_2 = nl_binary_7;
    (void)nl_local_2;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
