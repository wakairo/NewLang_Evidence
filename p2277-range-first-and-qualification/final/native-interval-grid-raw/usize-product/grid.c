#define main qualified_main
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_fn_10(const size_t nl_local_1, const size_t nl_local_2);
static void nl_fn_11(void);

static size_t nl_fn_10(const size_t nl_local_1, const size_t nl_local_2)
{
    (void)nl_local_1;
    (void)nl_local_2;
    const _Bool nl_binary_4 = nl_local_1 >= ((size_t)UINTMAX_C(512));
    _Bool nl_if_value_1_5;
    if (nl_binary_4) {
        const _Bool nl_binary_4 = nl_local_1 <= ((size_t)UINTMAX_C(1024));
        nl_if_value_1_5 = nl_binary_4;
    } else {
        nl_if_value_1_5 = 0;
    }
    if (!(nl_if_value_1_5)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_10 = nl_local_2 >= ((size_t)UINTMAX_C(1));
    _Bool nl_if_value_1_11;
    if (nl_binary_10) {
        const _Bool nl_binary_4 = nl_local_2 <= ((size_t)UINTMAX_C(16));
        nl_if_value_1_11 = nl_binary_4;
    } else {
        nl_if_value_1_11 = 0;
    }
    if (!(nl_if_value_1_11)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const size_t nl_binary_16 = nl_local_1 * nl_local_2;
    return nl_binary_16;
}

static void nl_fn_11(void)
{
    const size_t nl_actual_2_0 = ((size_t)UINTMAX_C(1024));
    const size_t nl_actual_2_1 = ((size_t)UINTMAX_C(16));
    const size_t nl_call_2 = nl_fn_10(nl_actual_2_0, nl_actual_2_1);
    const size_t nl_local_3 = nl_call_2;
    (void)nl_local_3;
    (void)nl_local_3;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}

#undef main
int main(void)
{
    for (int x = 512; x <= 1024; ++x) {
        for (int y = 1; y <= 16; ++y) {
            if ((intmax_t)nl_fn_10((size_t)x, (size_t)y) != (intmax_t)x * (intmax_t)y) return 1;
        }
    }
    return 0;
}
