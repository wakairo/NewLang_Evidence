#include <stdlib.h>
static unsigned seen_changes, seen_exits;
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static uint8_t nl_fn_11(const size_t nl_local_1);
static void nl_fn_10(void);

static uint8_t nl_fn_11(const size_t nl_local_1)
{
    (void)nl_local_1;
    const _Bool nl_binary_4 = nl_local_1 < ((size_t)UINTMAX_C(2));
    uint8_t nl_if_value_1_5;
    if (nl_binary_4) {
        nl_if_value_1_5 = 53;
    } else {
        nl_if_value_1_5 = 149;
    }
    const uint8_t nl_local_2 = nl_if_value_1_5;
    (void)nl_local_2;
    const uint8_t nl_local_3 = nl_local_2;
    (void)nl_local_3;
    return nl_local_3;
}

static void nl_fn_10(void)
{
    const size_t nl_actual_2_0 = ((size_t)UINTMAX_C(0));
    const uint8_t nl_call_2 = nl_fn_11(nl_actual_2_0);
    const uint8_t nl_local_4 = nl_call_2;
    (void)nl_local_4;
    const size_t nl_actual_6_0 = ((size_t)UINTMAX_C(2));
    const uint8_t nl_call_6 = nl_fn_11(nl_actual_6_0);
    const uint8_t nl_local_8 = nl_call_6;
    (void)nl_local_8;
    const size_t nl_actual_10_0 = ((size_t)UINTMAX_C(5));
    const uint8_t nl_call_10 = nl_fn_11(nl_actual_10_0);
    const uint8_t nl_local_12 = nl_call_10;
    (void)nl_local_12;
    if (nl_local_4 != 53) abort();
    if (nl_local_8 != 149) abort();
    if (nl_local_12 != 149) abort();
    return;
}

int main(void)
{
    nl_fn_10();
    if (seen_changes != 0 || seen_exits != 0) abort();
    return 0;
}
