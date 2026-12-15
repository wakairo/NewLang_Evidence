#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
_Static_assert(UINT16_MAX == 65535 && sizeof(uint16_t) == 2 && _Alignof(uint16_t) == 2, "NewLang requires the checked u16 target layout");
static int8_t nl_fn_10(const uint16_t nl_local_1, const _Bool nl_local_2);
static void nl_fn_11(void);

static int8_t nl_fn_10(const uint16_t nl_local_1, const _Bool nl_local_2)
{
    (void)nl_local_1;
    (void)nl_local_2;
    const uint16_t nl_int_4_0 = nl_local_1;
    const uint16_t nl_int_4_1 = ((uint16_t)UINT16_C(127));
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 <= (uintmax_t)nl_int_4_1);
    int8_t nl_if_value_1_5;
    if (nl_binary_4) {
        nl_if_value_1_5 = ((int8_t)(nl_local_1));
    } else {
        nl_if_value_1_5 = ((int8_t)(-INTMAX_C(41) - INTMAX_C(1)));
    }
    return nl_if_value_1_5;
}

static void nl_fn_11(void)
{
    const uint16_t nl_actual_2_0 = ((uint16_t)UINT16_C(127));
    const uint8_t nl_int_6_0 = 0;
    const uint8_t nl_int_6_1 = 1;
    const _Bool nl_binary_6 = (_Bool)((uintmax_t)nl_int_6_0 != (uintmax_t)nl_int_6_1);
    const _Bool nl_actual_2_1 = nl_binary_6;
    const int8_t nl_call_2 = nl_fn_10(nl_actual_2_0, nl_actual_2_1);
    const int8_t nl_local_3 = nl_call_2;
    if (nl_local_3 != 127) abort();
    (void)nl_local_3;
    (void)nl_local_3;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
