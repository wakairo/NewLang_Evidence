#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_fn_10(const size_t nl_local_1);
static void nl_fn_11(void);

static size_t nl_fn_10(const size_t nl_local_1)
{
    (void)nl_local_1;
    const size_t nl_binary_4 = nl_local_1 / ((size_t)UINTMAX_C(7));
    const size_t nl_local_2 = nl_binary_4;
    (void)nl_local_2;
    const size_t nl_local_3 = ((size_t)UINTMAX_C(6));
    (void)nl_local_3;
    const size_t nl_binary_12 = nl_local_2 % nl_local_3;
    return nl_binary_12;
}

static void nl_fn_11(void)
{
    const size_t nl_actual_2_0 = ((size_t)UINTMAX_C(81));
    const size_t nl_call_2 = nl_fn_10(nl_actual_2_0);
    const size_t nl_local_4 = nl_call_2;
    if (nl_local_4 != 5) abort();
    (void)nl_local_4;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
