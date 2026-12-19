#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
_Static_assert(UINT16_MAX == 65535 && sizeof(uint16_t) == 2 && _Alignof(uint16_t) == 2, "NewLang requires the checked u16 target layout");
static uint32_t nl_fn_11(const uint8_t nl_local_1);
static void nl_fn_10(void);

static uint32_t nl_fn_11(const uint8_t nl_local_1)
{
    (void)nl_local_1;
    const uint32_t nl_local_2 = (uint32_t)(uint16_t)nl_local_1;
    (void)nl_local_2;
    uint32_t nl_loop_value_8;
    uint32_t nl_loop_carry_8 = nl_local_2;
    for (;;) {
        const uint32_t nl_local_3 = nl_loop_carry_8;
        (void)nl_local_3;
        const uint32_t nl_int_4_0 = nl_local_3;
        const uint32_t nl_int_4_1 = ((uint32_t)UINTMAX_C(256));
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 < (uintmax_t)nl_int_4_1);
        if (nl_binary_4) {
            const uint32_t nl_int_4_0 = nl_local_3;
            const uint32_t nl_int_4_1 = ((uint32_t)UINTMAX_C(1));
            const uint32_t nl_binary_4 = (uint32_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
            const uint32_t nl_loop_next_5_0 = nl_binary_4;
            nl_loop_carry_8 = nl_loop_next_5_0;
            continue;
        } else {
            nl_loop_value_8 = nl_local_3;
            break;
        }
    }
    return nl_loop_value_8;
}

static void nl_fn_10(void)
{
    const uint8_t nl_actual_2_0 = 255;
    const uint32_t nl_call_2 = nl_fn_11(nl_actual_2_0);
    const uint32_t nl_local_3 = nl_call_2;
    (void)nl_local_3;
    const uint32_t nl_int_8_0 = nl_local_3;
    const uint32_t nl_int_8_1 = ((uint32_t)UINTMAX_C(256));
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
