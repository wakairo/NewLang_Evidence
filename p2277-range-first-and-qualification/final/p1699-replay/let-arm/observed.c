#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_fn_11(const size_t nl_local_3);
static void nl_fn_10(void);

static size_t nl_fn_11(const size_t nl_local_3)
{
    (void)nl_local_3;
    const _Bool nl_binary_4 = nl_local_3 < ((size_t)UINTMAX_C(1024));
    size_t nl_if_value_1_5;
    if (nl_binary_4) {
        const size_t nl_int_4_0 = nl_local_3;
        const size_t nl_int_4_1 = ((size_t)UINTMAX_C(64));
        const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 * (uintmax_t)nl_int_4_1);
        const size_t nl_local_4 = nl_binary_4;
        (void)nl_local_4;
        nl_if_value_1_5 = nl_local_4;
    } else {
        nl_if_value_1_5 = ((size_t)UINTMAX_C(0));
    }
    return nl_if_value_1_5;
}

static void nl_fn_10(void)
{
    const size_t nl_local_1 = ((size_t)UINTMAX_C(1));
    (void)nl_local_1;
    const _Bool nl_binary_7 = nl_local_1 < ((size_t)UINTMAX_C(2));
    size_t nl_if_value_1_8;
    if (nl_binary_7) {
        nl_if_value_1_8 = ((size_t)UINTMAX_C(1023));
    } else {
        nl_if_value_1_8 = ((size_t)UINTMAX_C(1024));
    }
    const size_t nl_local_2 = nl_if_value_1_8;
    (void)nl_local_2;
    const size_t nl_actual_11_0 = nl_local_2;
    const size_t nl_call_11 = nl_fn_11(nl_actual_11_0);
    const size_t nl_local_4 = nl_call_11;
    (void)nl_local_4;
    const size_t nl_local_5 = nl_local_4;
    if (nl_local_5 != 65472) abort();
    (void)nl_local_5;
    (void)nl_local_5;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
