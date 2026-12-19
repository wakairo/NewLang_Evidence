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
    const uint16_t nl_local_2 = (uint16_t)nl_local_1;
    (void)nl_local_2;
    const uint32_t nl_int_9_0 = (uint32_t)nl_local_2;
    const uint32_t nl_int_9_1 = ((uint32_t)UINTMAX_C(1));
    const uint32_t nl_binary_9 = (uint32_t)((uintmax_t)nl_int_9_0 + (uintmax_t)nl_int_9_1);
    return nl_binary_9;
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
