#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    int64_t nl_loop_value_3;
    int64_t nl_loop_carry_3 = ((int64_t)UINTMAX_C(0));
    for (;;) {
        const int64_t nl_local_1 = nl_loop_carry_3;
        (void)nl_local_1;
        const int64_t nl_int_4_0 = nl_local_1;
        const int64_t nl_int_4_1 = ((int64_t)UINTMAX_C(3));
        const _Bool nl_binary_4 = (_Bool)((intmax_t)nl_int_4_0 < (intmax_t)nl_int_4_1);
        if (nl_binary_4) {
            const int64_t nl_int_4_0 = nl_local_1;
            const int64_t nl_int_4_1 = ((int64_t)UINTMAX_C(1));
            const uintmax_t nl_bits_4 = ((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1) & UINTMAX_C(18446744073709551615);
            const int64_t nl_binary_4 = (int64_t)(nl_bits_4 <= UINTMAX_C(9223372036854775807) ? (intmax_t)nl_bits_4 : -INTMAX_C(1) - (intmax_t)(UINTMAX_C(18446744073709551615) ^ nl_bits_4));
            const int64_t nl_loop_next_5_0 = nl_binary_4;
            nl_loop_carry_3 = nl_loop_next_5_0;
            continue;
        } else {
            nl_loop_value_3 = nl_local_1;
            break;
        }
    }
    const int64_t nl_local_1 = nl_loop_value_3;
    (void)nl_local_1;
    const int64_t nl_int_8_0 = nl_local_1;
    const int64_t nl_int_8_1 = ((int64_t)UINTMAX_C(3));
    const _Bool nl_binary_8 = (_Bool)((intmax_t)nl_int_8_0 == (intmax_t)nl_int_8_1);
    if (!(nl_binary_8)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
