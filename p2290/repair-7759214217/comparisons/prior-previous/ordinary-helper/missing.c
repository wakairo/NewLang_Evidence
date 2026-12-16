#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static void nl_fn_10(const uint8_t nl_local_3);
static void nl_fn_11(void);

static void nl_fn_10(const uint8_t nl_local_3)
{
    (void)nl_local_3;
    const int16_t nl_local_4 = ((int16_t)UINTMAX_C(1));
    (void)nl_local_4;
    const uint8_t nl_local_5 = nl_local_3;
    (void)nl_local_5;
    return;
}

static void nl_fn_11(void)
{
    const _Bool nl_binary_4 = ((size_t)UINTMAX_C(1)) < ((size_t)UINTMAX_C(2));
    uint8_t nl_if_value_1_5;
    if (nl_binary_4) {
        nl_if_value_1_5 = 9;
    } else {
        nl_if_value_1_5 = 7;
    }
    const uint8_t nl_local_1 = nl_if_value_1_5;
    (void)nl_local_1;
    const uint8_t nl_local_2 = 9;
    (void)nl_local_2;
    const uint8_t nl_actual_11_0 = nl_local_2;
    nl_fn_10(nl_actual_11_0);
    const uint8_t nl_local_6 = nl_local_1;
    (void)nl_local_6;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
