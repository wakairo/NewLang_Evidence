#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    int16_t nl_loop_value_4;
    uint8_t nl_loop_carry_4 = 0;
    int16_t nl_loop_carry_4_1 = ((int16_t)(-INTMAX_C(0) - INTMAX_C(1)));
    for (;;) {
        const uint8_t nl_local_1 = nl_loop_carry_4;
        (void)nl_local_1;
        const int16_t nl_local_2 = nl_loop_carry_4_1;
        (void)nl_local_2;
        const uint8_t nl_int_4_0 = nl_local_1;
        const uint8_t nl_int_4_1 = 2;
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 < (uintmax_t)nl_int_4_1);
        if (nl_binary_4) {
            const uint8_t nl_int_4_0 = nl_local_1;
            const uint8_t nl_int_4_1 = 1;
            const uint8_t nl_binary_4 = (uint8_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
            const uint8_t nl_loop_next_7_0 = nl_binary_4;
            const int16_t nl_loop_next_7_1 = (int16_t)nl_local_1;
            nl_loop_carry_4 = nl_loop_next_7_0;
            nl_loop_carry_4_1 = nl_loop_next_7_1;
            continue;
        } else {
            const uint8_t nl_int_4_0 = nl_local_1;
            const uint8_t nl_int_4_1 = 5;
            const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 < (uintmax_t)nl_int_4_1);
            if (nl_binary_4) {
                const uint8_t nl_int_4_0 = nl_local_1;
                const uint8_t nl_int_4_1 = 2;
                const uint8_t nl_binary_4 = (uint8_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                const uint8_t nl_loop_next_7_0 = nl_binary_4;
                const int16_t nl_loop_next_7_1 = (int16_t)nl_local_1;
                nl_loop_carry_4 = nl_loop_next_7_0;
                nl_loop_carry_4_1 = nl_loop_next_7_1;
                continue;
            } else {
                nl_loop_value_4 = nl_local_2;
                break;
            }
        }
    }
    const int16_t nl_local_1 = nl_loop_value_4;
    (void)nl_local_1;
    const int16_t nl_int_9_0 = nl_local_1;
    const int16_t nl_int_9_1 = ((int16_t)UINTMAX_C(4));
    const _Bool nl_binary_9 = (_Bool)((intmax_t)nl_int_9_0 == (intmax_t)nl_int_9_1);
    if (!(nl_binary_9)) {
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
