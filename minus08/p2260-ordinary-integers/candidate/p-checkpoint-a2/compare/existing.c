#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
static _Bool nl_fn_12(const int16_t nl_local_1, const int16_t nl_local_2);
static _Bool nl_fn_10(const uint8_t nl_local_4, const uint8_t nl_local_5);
static void nl_fn_11(void);

static _Bool nl_fn_12(const int16_t nl_local_1, const int16_t nl_local_2)
{
    (void)nl_local_1;
    (void)nl_local_2;
    const int16_t nl_int_4_0 = nl_local_1;
    const int16_t nl_int_4_1 = nl_local_2;
    const _Bool nl_binary_4 = (intmax_t)nl_int_4_0 < (intmax_t)nl_int_4_1;
    return nl_binary_4;
}

static _Bool nl_fn_10(const uint8_t nl_local_4, const uint8_t nl_local_5)
{
    (void)nl_local_4;
    (void)nl_local_5;
    const uint8_t nl_int_4_0 = nl_local_4;
    const uint8_t nl_int_4_1 = nl_local_5;
    const _Bool nl_binary_4 = (uintmax_t)nl_int_4_0 >= (uintmax_t)nl_int_4_1;
    return nl_binary_4;
}

static void nl_fn_11(void)
{
    const int16_t nl_actual_2_0 = ((int16_t)(-INTMAX_C(2) - INTMAX_C(1)));
    const int16_t nl_actual_2_1 = ((int16_t)UINTMAX_C(1));
    const _Bool nl_call_2 = nl_fn_12(nl_actual_2_0, nl_actual_2_1);
    const _Bool nl_local_3 = nl_call_2;
    (void)nl_local_3;
    const uint8_t nl_actual_7_0 = 2;
    const uint8_t nl_actual_7_1 = 2;
    const _Bool nl_call_7 = nl_fn_10(nl_actual_7_0, nl_actual_7_1);
    const _Bool nl_local_6 = nl_call_7;
    (void)nl_local_6;
    (void)nl_local_3;
    (void)nl_local_6;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
