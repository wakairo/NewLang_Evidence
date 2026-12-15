#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
static int8_t nl_fn_10(const int8_t nl_local_2);
static int16_t nl_fn_11(const int8_t nl_local_1);
static void nl_fn_12(void);

static int8_t nl_fn_10(const int8_t nl_local_2)
{
    puts("actual");
    (void)nl_local_2;
    return nl_local_2;
}

static int16_t nl_fn_11(const int8_t nl_local_1)
{
    (void)nl_local_1;
    const int8_t nl_actual_2_0 = nl_local_1;
    const int8_t nl_call_2 = nl_fn_10(nl_actual_2_0);
    const int16_t nl_int_6_0 = ((int16_t)(nl_call_2));
    const int16_t nl_int_6_1 = ((int16_t)UINTMAX_C(0));
    const int16_t nl_binary_6 = (int16_t)((intmax_t)nl_int_6_0 - (intmax_t)nl_int_6_1);
    return nl_binary_6;
}

static void nl_fn_12(void)
{
    const int8_t nl_actual_2_0 = ((int8_t)(-INTMAX_C(16) - INTMAX_C(1)));
    const int16_t nl_call_2 = nl_fn_11(nl_actual_2_0);
    const int16_t nl_local_3 = nl_call_2;
    if (nl_local_3 != -17) abort();
    (void)nl_local_3;
    (void)nl_local_3;
    return;
}

int main(void)
{
    nl_fn_12();
    return 0;
}
