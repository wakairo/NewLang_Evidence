#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_fn_10(const uint8_t nl_local_1);
static void nl_fn_11(void);

static size_t nl_fn_10(const uint8_t nl_local_1)
{
    (void)nl_local_1;
    for (;;) {
        const uint8_t nl_int_4_0 = nl_local_1;
        const uint8_t nl_int_4_1 = 7;
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
        if (nl_binary_4) {
            return ((size_t)UINTMAX_C(10));
        } else {
            continue;
        }
    }
}

static void nl_fn_11(void)
{
    const uint8_t nl_actual_2_0 = 7;
    const size_t nl_call_2 = nl_fn_10(nl_actual_2_0);
    const size_t nl_local_2 = nl_call_2;
    (void)nl_local_2;
    const _Bool nl_binary_8 = nl_local_2 == ((size_t)UINTMAX_C(10));
    if (!(nl_binary_8)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
