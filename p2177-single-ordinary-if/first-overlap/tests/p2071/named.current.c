#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static _Bool nl_fn_11(const _Bool nl_local_2);
static void nl_fn_10(void);

static _Bool nl_fn_11(const _Bool nl_local_2)
{
    (void)nl_local_2;
    const _Bool nl_local_3 = nl_local_2;
    (void)nl_local_3;
    return nl_local_3;
}

static void nl_fn_10(void)
{
    const _Bool nl_binary_4 = ((size_t)UINTMAX_C(7)) < ((size_t)UINTMAX_C(19));
    const _Bool nl_local_1 = nl_binary_4;
    (void)nl_local_1;
    const _Bool nl_actual_7_0 = nl_local_1;
    const _Bool nl_call_7 = nl_fn_11(nl_actual_7_0);
    const _Bool nl_local_4 = nl_call_7;
    (void)nl_local_4;
    const _Bool nl_local_5 = nl_local_4;
    (void)nl_local_5;
    uint8_t nl_if_value_1_15;
    if (nl_local_5) {
        nl_if_value_1_15 = 164;
    } else {
        nl_if_value_1_15 = 53;
    }
    const uint8_t nl_local_6 = nl_if_value_1_15;
    (void)nl_local_6;
    const uint8_t nl_local_7 = nl_local_6;
    (void)nl_local_7;
    const _Bool nl_local_8 = nl_local_1;
    (void)nl_local_8;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
