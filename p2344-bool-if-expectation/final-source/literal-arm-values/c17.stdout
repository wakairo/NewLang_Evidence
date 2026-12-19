#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    uint8_t nl_if_value_1_3;
    if (((_Bool)1)) {
        nl_if_value_1_3 = 19;
    } else {
        nl_if_value_1_3 = 43;
    }
    const uint8_t nl_local_1 = nl_if_value_1_3;
    (void)nl_local_1;
    uint8_t nl_if_value_1_7;
    if (((_Bool)0)) {
        nl_if_value_1_7 = 61;
    } else {
        nl_if_value_1_7 = 97;
    }
    const uint8_t nl_local_2 = nl_if_value_1_7;
    (void)nl_local_2;
    const uint8_t nl_int_12_0 = nl_local_1;
    const uint8_t nl_int_12_1 = 19;
    const _Bool nl_binary_12 = (_Bool)((uintmax_t)nl_int_12_0 == (uintmax_t)nl_int_12_1);
    if (!(nl_binary_12)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_17_0 = nl_local_2;
    const uint8_t nl_int_17_1 = 97;
    const _Bool nl_binary_17 = (_Bool)((uintmax_t)nl_int_17_0 == (uintmax_t)nl_int_17_1);
    if (!(nl_binary_17)) {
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
