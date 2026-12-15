#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
static uint8_t nl_fn_10(const uint8_t nl_local_1, const uint8_t nl_local_2);
static void nl_fn_11(void);

static uint8_t nl_fn_10(const uint8_t nl_local_1, const uint8_t nl_local_2)
{
    (void)nl_local_1;
    (void)nl_local_2;
    const uint8_t nl_int_4_0 = nl_local_1;
    const uint8_t nl_int_4_1 = 10;
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 >= (uintmax_t)nl_int_4_1);
    if (!(nl_binary_4)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_9_0 = nl_local_2;
    const uint8_t nl_int_9_1 = 10;
    const _Bool nl_binary_9 = (_Bool)((uintmax_t)nl_int_9_0 <= (uintmax_t)nl_int_9_1);
    _Bool nl_if_value_1_10;
    if (nl_binary_9) {
        uint8_t nl_block_result_2;
        {
            const uint8_t nl_int_5_0 = nl_local_1;
            const uint8_t nl_int_5_1 = nl_local_2;
            const uint8_t nl_binary_5 = (uint8_t)((uintmax_t)nl_int_5_0 - (uintmax_t)nl_int_5_1);
            nl_block_result_2 = nl_binary_5;
        }
        const uint8_t nl_int_7_0 = nl_block_result_2;
        const uint8_t nl_int_7_1 = 5;
        const _Bool nl_binary_7 = (_Bool)((uintmax_t)nl_int_7_0 == (uintmax_t)nl_int_7_1);
        nl_if_value_1_10 = nl_binary_7;
    } else {
        nl_if_value_1_10 = 0;
    }
    if (!(nl_if_value_1_10)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return nl_local_1;
}

static void nl_fn_11(void)
{
    const uint8_t nl_actual_2_0 = 14;
    const uint8_t nl_actual_2_1 = 9;
    const uint8_t nl_call_2 = nl_fn_10(nl_actual_2_0, nl_actual_2_1);
    const uint8_t nl_local_3 = nl_call_2;
    if (nl_local_3 != 14) abort();
    (void)nl_local_3;
    (void)nl_local_3;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
