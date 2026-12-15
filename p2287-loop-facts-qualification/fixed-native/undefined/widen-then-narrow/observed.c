#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(UINT16_MAX == 65535 && sizeof(uint16_t) == 2 && _Alignof(uint16_t) == 2, "NewLang requires the checked u16 target layout");
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    const uint8_t nl_local_1 = 43;
    (void)nl_local_1;
    const size_t nl_local_2 = ((size_t)(nl_local_1));
    (void)nl_local_2;
    const uint16_t nl_local_3 = ((uint16_t)(nl_local_2));
    if (nl_local_3 != 43) abort();
    (void)nl_local_3;
    (void)nl_local_3;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
