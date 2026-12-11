#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static void nl_fn_10(void);

static void nl_fn_10(void)
{
    const size_t nl_local_1 = ((size_t)UINTMAX_C(23));
    (void)nl_local_1;
    const size_t nl_local_2 = ((size_t)UINTMAX_C(4));
    (void)nl_local_2;
    const _Bool nl_binary_10 = nl_local_2 < nl_local_1;
    size_t nl_if_value_1_11;
    if (nl_binary_10) {
        const size_t nl_binary_4 = nl_local_1 / ((size_t)UINTMAX_C(4));
        nl_if_value_1_11 = nl_binary_4;
    } else {
        const size_t nl_binary_4 = nl_local_1 % ((size_t)UINTMAX_C(4));
        nl_if_value_1_11 = nl_binary_4;
    }
    const size_t nl_local_3 = nl_if_value_1_11;
    (void)nl_local_3;
    const _Bool nl_binary_16 = nl_local_1 < nl_local_2;
    size_t nl_if_value_1_17;
    if (nl_binary_16) {
        const size_t nl_binary_4 = nl_local_1 / ((size_t)UINTMAX_C(4));
        nl_if_value_1_17 = nl_binary_4;
    } else {
        const size_t nl_binary_4 = nl_local_1 % ((size_t)UINTMAX_C(4));
        nl_if_value_1_17 = nl_binary_4;
    }
    const size_t nl_local_4 = nl_if_value_1_17;
    (void)nl_local_4;
    const size_t nl_local_5 = nl_local_3;
    (void)nl_local_5;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
