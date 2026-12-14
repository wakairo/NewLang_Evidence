#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_fn_11(const _Bool nl_local_4);
static void nl_fn_10(void);

static size_t nl_fn_11(const _Bool nl_local_4)
{
    (void)nl_local_4;
    size_t nl_if_value_1_3;
    if (nl_local_4) {
        nl_if_value_1_3 = ((size_t)UINTMAX_C(107));
    } else {
        nl_if_value_1_3 = ((size_t)UINTMAX_C(61));
    }
    const size_t nl_local_5 = nl_if_value_1_3;
    (void)nl_local_5;
    size_t nl_if_value_1_7;
    if (nl_local_4) {
        const size_t nl_binary_4 = nl_local_5 / ((size_t)UINTMAX_C(9));
        nl_if_value_1_7 = nl_binary_4;
    } else {
        const size_t nl_binary_4 = nl_local_5 % ((size_t)UINTMAX_C(8));
        nl_if_value_1_7 = nl_binary_4;
    }
    return nl_if_value_1_7;
}

static void nl_fn_10(void)
{
    const size_t nl_local_1 = ((size_t)UINTMAX_C(80));
    (void)nl_local_1;
    const _Bool nl_binary_7 = ((size_t)UINTMAX_C(44)) < nl_local_1;
    const _Bool nl_local_2 = nl_binary_7;
    (void)nl_local_2;
    const _Bool nl_binary_12 = ((size_t)UINTMAX_C(117)) < nl_local_1;
    const _Bool nl_local_3 = nl_binary_12;
    (void)nl_local_3;
    const _Bool nl_actual_15_0 = nl_local_2;
    const size_t nl_call_15 = nl_fn_11(nl_actual_15_0);
    const size_t nl_local_6 = nl_call_15;
    (void)nl_local_6;
    const _Bool nl_actual_19_0 = nl_local_3;
    const size_t nl_call_19 = nl_fn_11(nl_actual_19_0);
    const size_t nl_local_9 = nl_call_19;
    (void)nl_local_9;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
