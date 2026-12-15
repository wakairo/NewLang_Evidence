#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
typedef struct { uint8_t f0; uint8_t f1; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 1, "NewLang nominal field layout");
static uint8_t nl_fn_10(nl_type_10 nl_local_2, const uint8_t nl_local_3, const uint8_t nl_local_4);
static void nl_fn_11(void);

static uint8_t nl_fn_10(nl_type_10 nl_local_2, const uint8_t nl_local_3, const uint8_t nl_local_4)
{
    (void)nl_local_2;
    (void)nl_local_3;
    (void)nl_local_4;
    const uint8_t nl_int_4_0 = nl_local_2.f0;
    const uint8_t nl_int_4_1 = 10;
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 >= (uintmax_t)nl_int_4_1);
    if (!(nl_binary_4)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_9_0 = nl_local_4;
    const uint8_t nl_int_9_1 = 10;
    const _Bool nl_binary_9 = (_Bool)((uintmax_t)nl_int_9_0 <= (uintmax_t)nl_int_9_1);
    if (!(nl_binary_9)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_local_5 = nl_local_2.f0;
    (void)nl_local_5;
    {
        uint8_t *const nl_local_6 = &nl_local_2.f0;
        (void)nl_local_6;
        const uint8_t nl_incoming_17 = nl_local_3;
        const uint8_t nl_replace_old_17 = *nl_local_6;
        *nl_local_6 = nl_incoming_17;
        (void)nl_replace_old_17;
    }
    const uint8_t nl_int_25_0 = nl_local_2.f0;
    const uint8_t nl_int_25_1 = 10;
    const _Bool nl_binary_25 = (_Bool)((uintmax_t)nl_int_25_0 >= (uintmax_t)nl_int_25_1);
    if (!(nl_binary_25)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_30_0 = nl_local_2.f0;
    const uint8_t nl_int_30_1 = nl_local_4;
    const uint8_t nl_binary_30 = (uint8_t)((uintmax_t)nl_int_30_0 - (uintmax_t)nl_int_30_1);
    return nl_binary_30;
}

static void nl_fn_11(void)
{
    const uint8_t nl_member_4 = 14;
    const uint8_t nl_member_6 = 12;
    const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    const nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const nl_type_10 nl_actual_9_0 = nl_local_1;
    const uint8_t nl_actual_9_1 = 14;
    const uint8_t nl_actual_9_2 = 9;
    const uint8_t nl_call_9 = nl_fn_10(nl_actual_9_0, nl_actual_9_1, nl_actual_9_2);
    const uint8_t nl_local_7 = nl_call_9;
    if (nl_local_7 != 5) abort();
    (void)nl_local_7;
    (void)nl_local_7;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
