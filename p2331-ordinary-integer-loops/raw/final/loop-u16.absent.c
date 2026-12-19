#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
_Static_assert(UINT16_MAX == 65535 && sizeof(uint16_t) == 2 && _Alignof(uint16_t) == 2, "NewLang requires the checked u16 target layout");
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    uint16_t nl_loop_value_3;
    uint16_t nl_loop_carry_3 = ((uint16_t)UINT16_C(0));
    for (;;) {
        const uint16_t nl_local_1 = nl_loop_carry_3;
        (void)nl_local_1;
        const uint16_t nl_int_4_0 = nl_local_1;
        const uint16_t nl_int_4_1 = ((uint16_t)UINT16_C(3));
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 < (uintmax_t)nl_int_4_1);
        if (nl_binary_4) {
            const uint16_t nl_int_4_0 = nl_local_1;
            const uint16_t nl_int_4_1 = ((uint16_t)UINT16_C(1));
            const uint16_t nl_binary_4 = (uint16_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
            const uint16_t nl_loop_next_5_0 = nl_binary_4;
            nl_loop_carry_3 = nl_loop_next_5_0;
            continue;
        } else {
            nl_loop_value_3 = nl_local_1;
            break;
        }
    }
    const uint16_t nl_local_1 = nl_loop_value_3;
    (void)nl_local_1;
    const uint16_t nl_int_8_0 = nl_local_1;
    const uint16_t nl_int_8_1 = ((uint16_t)UINT16_C(3));
    const _Bool nl_binary_8 = (_Bool)((uintmax_t)nl_int_8_0 == (uintmax_t)nl_int_8_1);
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
