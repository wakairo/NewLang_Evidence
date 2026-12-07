#include <stdint.h>
#include <stdio.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

typedef struct { uint8_t f0; uint8_t f1; } nl_type_10;

static uint8_t nl_fn_12(const nl_type_10 nl_local_6, const _Bool nl_local_7);
static _Bool nl_fn_10(const _Bool nl_local_11, const nl_type_10 nl_local_12);
static void nl_fn_11(void);

static uint8_t nl_fn_12(const nl_type_10 nl_local_6, const _Bool nl_local_7)
{
    (void)nl_local_6;
    (void)nl_local_7;
    const _Bool nl_local_8 = nl_local_7;
    (void)nl_local_8;
    (void)nl_local_8;
    const uint8_t nl_local_9 = nl_local_6.f0;
    (void)nl_local_9;
    printf("%ju,%ju,%ju\n", (uintmax_t)nl_local_7, (uintmax_t)nl_local_8, (uintmax_t)nl_local_9);
    return nl_local_9;
}

static _Bool nl_fn_10(const _Bool nl_local_11, const nl_type_10 nl_local_12)
{
    (void)nl_local_11;
    (void)nl_local_12;
    const uint8_t nl_local_13 = nl_local_12.f1;
    (void)nl_local_13;
    (void)nl_local_13;
    const _Bool nl_local_14 = nl_local_11;
    (void)nl_local_14;
    printf("%ju,%ju,%ju\n", (uintmax_t)nl_local_11, (uintmax_t)nl_local_13, (uintmax_t)nl_local_14);
    return nl_local_14;
}

static void nl_fn_11(void)
{
    const uint8_t nl_member_4 = 53;
    const uint8_t nl_member_6 = 218;
    const nl_type_10 nl_product_2 = { .f1 = nl_member_4, .f0 = nl_member_6, };
    const nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const size_t nl_local_2 = ((size_t)UINTMAX_C(7));
    (void)nl_local_2;
    const size_t nl_local_3 = ((size_t)UINTMAX_C(8));
    (void)nl_local_3;
    const _Bool nl_binary_17 = nl_local_2 < nl_local_3;
    const _Bool nl_local_4 = nl_binary_17;
    (void)nl_local_4;
    const _Bool nl_binary_22 = nl_local_3 < nl_local_2;
    const _Bool nl_local_5 = nl_binary_22;
    (void)nl_local_5;
    const nl_type_10 nl_actual_25_0 = nl_local_1;
    const _Bool nl_actual_25_1 = nl_local_4;
    const uint8_t nl_call_25 = nl_fn_12(nl_actual_25_0, nl_actual_25_1);
    const uint8_t nl_local_10 = nl_call_25;
    (void)nl_local_10;
    const _Bool nl_actual_30_0 = nl_local_4;
    const nl_type_10 nl_actual_30_1 = nl_local_1;
    const _Bool nl_call_30 = nl_fn_10(nl_actual_30_0, nl_actual_30_1);
    const _Bool nl_local_15 = nl_call_30;
    (void)nl_local_15;
    const _Bool nl_actual_35_0 = nl_local_5;
    const nl_type_10 nl_actual_35_1 = nl_local_1;
    const _Bool nl_call_35 = nl_fn_10(nl_actual_35_0, nl_actual_35_1);
    const _Bool nl_local_20 = nl_call_35;
    (void)nl_local_20;
    const _Bool nl_local_21 = nl_local_15;
    (void)nl_local_21;
    const _Bool nl_local_22 = nl_local_20;
    (void)nl_local_22;
    const uint8_t nl_local_23 = nl_local_1.f0;
    (void)nl_local_23;
    const uint8_t nl_local_24 = nl_local_1.f1;
    (void)nl_local_24;
    printf("%ju,%ju,%ju,%ju,%ju,%ju,%ju,%ju,%ju,%ju,%ju\n", (uintmax_t)nl_local_2, (uintmax_t)nl_local_3, (uintmax_t)nl_local_4, (uintmax_t)nl_local_5, (uintmax_t)nl_local_10, (uintmax_t)nl_local_15, (uintmax_t)nl_local_20, (uintmax_t)nl_local_21, (uintmax_t)nl_local_22, (uintmax_t)nl_local_23, (uintmax_t)nl_local_24);
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
