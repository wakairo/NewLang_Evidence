#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
_Static_assert(UINT16_MAX == 65535 && sizeof(uint16_t) == 2 && _Alignof(uint16_t) == 2, "NewLang requires the checked u16 target layout");
static uint8_t nl_fn_11(const uint16_t nl_local_1);
static void nl_fn_10(void);

static uint8_t nl_fn_11(const uint16_t nl_local_1)
{
    (void)nl_local_1;
    const uint16_t nl_local_2 = ((uint16_t)UINT16_C(1));
    (void)nl_local_2;
    const uint16_t nl_int_7_0 = nl_local_1;
    const uint16_t nl_int_7_1 = ((uint16_t)UINT16_C(254));
    const _Bool nl_binary_7 = (_Bool)((uintmax_t)nl_int_7_0 > (uintmax_t)nl_int_7_1);
    if (nl_binary_7) {
        return 187;
    } else {
    }
    const uint16_t nl_int_14_0 = nl_local_1;
    const uint16_t nl_int_14_1 = nl_local_2;
    const uint16_t nl_binary_14 = (uint16_t)((uintmax_t)nl_int_14_0 + (uintmax_t)nl_int_14_1);
    const uint16_t nl_local_3 = nl_binary_14;
    (void)nl_local_3;
    const uint16_t nl_int_19_0 = nl_local_3;
    const uint16_t nl_int_19_1 = ((uint16_t)UINT16_C(350));
    const _Bool nl_binary_19 = (_Bool)((uintmax_t)nl_int_19_0 > (uintmax_t)nl_int_19_1);
    if (nl_binary_19) {
        return 188;
    } else {
    }
    return (uint8_t)nl_local_3;
}

static void nl_fn_10(void)
{
    const uint16_t nl_actual_2_0 = ((uint16_t)UINT16_C(254));
    const uint8_t nl_call_2 = nl_fn_11(nl_actual_2_0);
    const uint8_t nl_local_4 = nl_call_2;
    (void)nl_local_4;
    (void)nl_local_4;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
