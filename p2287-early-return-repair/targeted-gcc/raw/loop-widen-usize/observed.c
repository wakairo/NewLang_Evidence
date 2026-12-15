#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static void nl_fn_10(void);

static void nl_fn_10(void)
{
    const uint8_t nl_local_1 = 2;
    (void)nl_local_1;
    size_t nl_loop_value_6;
    size_t nl_loop_carry_6 = ((size_t)UINTMAX_C(1));
    for (;;) {
        const size_t nl_local_2 = nl_loop_carry_6;
        (void)nl_local_2;
        const _Bool nl_binary_4 = nl_local_2 <= ((size_t)UINTMAX_C(1));
        if (nl_binary_4) {
            const size_t nl_local_3 = ((size_t)(nl_local_1));
            (void)nl_local_3;
            const size_t nl_int_8_0 = nl_local_2;
            const size_t nl_int_8_1 = nl_local_3;
            const size_t nl_binary_8 = (size_t)((uintmax_t)nl_int_8_0 + (uintmax_t)nl_int_8_1);
            const size_t nl_loop_next_9_0 = nl_binary_8;
            nl_loop_carry_6 = nl_loop_next_9_0;
            continue;
        } else {
            nl_loop_value_6 = nl_local_2;
            break;
        }
    }
    const size_t nl_local_2 = nl_loop_value_6;
    if (nl_local_2 != 3) abort();
    (void)nl_local_2;
    (void)nl_local_2;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
