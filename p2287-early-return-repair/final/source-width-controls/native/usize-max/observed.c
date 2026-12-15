#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(UINT16_MAX == 65535 && sizeof(uint16_t) == 2 && _Alignof(uint16_t) == 2, "NewLang requires the checked u16 target layout");
static uint16_t nl_fn_10(const size_t nl_local_1);
static void nl_fn_11(void);

static uint16_t nl_fn_10(const size_t nl_local_1)
{
    (void)nl_local_1;
    const _Bool nl_binary_4 = nl_local_1 > ((size_t)UINTMAX_C(65534));
    if (nl_binary_4) {
        return ((uint16_t)UINT16_C(187));
    } else {
    }
    const size_t nl_int_11_0 = nl_local_1;
    const size_t nl_int_11_1 = ((size_t)UINTMAX_C(1));
    const size_t nl_binary_11 = (size_t)((uintmax_t)nl_int_11_0 + (uintmax_t)nl_int_11_1);
    return ((uint16_t)(nl_binary_11));
}

static void nl_fn_11(void)
{
    const size_t nl_actual_2_0 = ((size_t)UINTMAX_C(18446744073709551615));
    const uint16_t nl_call_2 = nl_fn_10(nl_actual_2_0);
    const uint16_t nl_local_2 = nl_call_2;
    if (nl_local_2 != 187) abort();
    (void)nl_local_2;
    (void)nl_local_2;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
