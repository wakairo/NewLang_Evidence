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
    uint8_t nl_local_1 = 7;
    (void)nl_local_1;
    uint16_t nl_loop_value_15;
    uint8_t nl_loan_result_5;
    {
        uint8_t *const nl_local_2 = &nl_local_1;
        (void)nl_local_2;
        const uint8_t nl_incoming_7 = 8;
        const uint8_t nl_replace_old_7 = *nl_local_2;
        *nl_local_2 = nl_incoming_7;
        nl_loan_result_5 = nl_replace_old_7;
    }
    uint8_t nl_loop_carry_15 = nl_loan_result_5;
    uint8_t nl_loan_result_10;
    {
        const uint8_t *const nl_local_3 = &nl_local_1;
        (void)nl_local_3;
        const uint8_t nl_read_13 = *nl_local_3;
        nl_loan_result_10 = nl_read_13;
    }
    uint16_t nl_loop_carry_15_1 = (uint16_t)nl_loan_result_10;
    for (;;) {
        const uint8_t nl_local_4 = nl_loop_carry_15;
        (void)nl_local_4;
        const uint16_t nl_local_5 = nl_loop_carry_15_1;
        (void)nl_local_5;
        const uint8_t nl_int_4_0 = nl_local_4;
        const uint8_t nl_int_4_1 = 7;
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
        if (nl_binary_4) {
            nl_loop_value_15 = nl_local_5;
            break;
        } else {
            nl_loop_value_15 = ((uint16_t)UINT16_C(999));
            break;
        }
    }
    const uint16_t nl_local_4 = nl_loop_value_15;
    (void)nl_local_4;
    const uint16_t nl_int_20_0 = nl_local_4;
    const uint16_t nl_int_20_1 = ((uint16_t)UINT16_C(8));
    const _Bool nl_binary_20 = (_Bool)((uintmax_t)nl_int_20_0 == (uintmax_t)nl_int_20_1);
    if (!(nl_binary_20)) {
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
