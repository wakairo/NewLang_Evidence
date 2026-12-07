#include <stdint.h>
#include <stdio.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

typedef struct { uint8_t f0; uint8_t f1; } nl_type_10;

static uint8_t nl_fn_12(const uint8_t nl_local_2);
static _Bool nl_fn_10(const size_t nl_local_6, const size_t nl_local_7);
static _Bool nl_fn_13(const nl_type_10 nl_local_9, const _Bool nl_local_10);
static void nl_fn_11(void);

static uint8_t nl_fn_12(const uint8_t nl_local_2)
{
    (void)nl_local_2;
    const uint8_t nl_local_3 = nl_local_2;
    (void)nl_local_3;
    printf("%ju,%ju\n", (uintmax_t)nl_local_2, (uintmax_t)nl_local_3);
    return nl_local_3;
}

static _Bool nl_fn_10(const size_t nl_local_6, const size_t nl_local_7)
{
    (void)nl_local_6;
    (void)nl_local_7;
    const _Bool nl_binary_4 = nl_local_6 < nl_local_7;
    const _Bool nl_local_8 = nl_binary_4;
    (void)nl_local_8;
    printf("%ju,%ju,%ju\n", (uintmax_t)nl_local_6, (uintmax_t)nl_local_7, (uintmax_t)nl_local_8);
    return nl_local_8;
}

static _Bool nl_fn_13(const nl_type_10 nl_local_9, const _Bool nl_local_10)
{
    (void)nl_local_9;
    (void)nl_local_10;
    const uint8_t nl_local_11 = nl_local_9.f1;
    (void)nl_local_11;
    const uint8_t nl_actual_5_0 = nl_local_11;
    const uint8_t nl_call_5 = nl_fn_12(nl_actual_5_0);
    const uint8_t nl_local_14 = nl_call_5;
    (void)nl_local_14;
    (void)nl_local_14;
    const _Bool nl_local_15 = nl_local_10;
    (void)nl_local_15;
    printf("%ju,%ju,%ju,%ju\n", (uintmax_t)nl_local_10, (uintmax_t)nl_local_11, (uintmax_t)nl_local_14, (uintmax_t)nl_local_15);
    return nl_local_15;
}

static void nl_fn_11(void)
{
    const uint8_t nl_member_4 = 26;
    const uint8_t nl_member_6 = 147;
    const nl_type_10 nl_product_2 = { .f1 = nl_member_4, .f0 = nl_member_6, };
    const nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const uint8_t nl_actual_11_0 = 209;
    const uint8_t nl_call_11 = nl_fn_12(nl_actual_11_0);
    const uint8_t nl_member_13 = nl_call_11;
    const uint8_t nl_actual_14_0 = 51;
    const uint8_t nl_call_14 = nl_fn_12(nl_actual_14_0);
    const uint8_t nl_member_16 = nl_call_14;
    const nl_type_10 nl_product_10 = { .f1 = nl_member_13, .f0 = nl_member_16, };
    const nl_type_10 nl_actual_9_0 = nl_product_10;
    const size_t nl_actual_17_0 = ((size_t)UINTMAX_C(2));
    const size_t nl_actual_17_1 = ((size_t)UINTMAX_C(3));
    const _Bool nl_call_17 = nl_fn_10(nl_actual_17_0, nl_actual_17_1);
    const _Bool nl_actual_9_1 = nl_call_17;
    const _Bool nl_call_9 = nl_fn_13(nl_actual_9_0, nl_actual_9_1);
    const _Bool nl_local_16 = nl_call_9;
    (void)nl_local_16;
    const nl_type_10 nl_actual_22_0 = nl_local_1;
    const size_t nl_actual_24_0 = ((size_t)UINTMAX_C(3));
    const size_t nl_actual_24_1 = ((size_t)UINTMAX_C(2));
    const _Bool nl_call_24 = nl_fn_10(nl_actual_24_0, nl_actual_24_1);
    const _Bool nl_actual_22_1 = nl_call_24;
    const _Bool nl_call_22 = nl_fn_13(nl_actual_22_0, nl_actual_22_1);
    const _Bool nl_local_27 = nl_call_22;
    (void)nl_local_27;
    const _Bool nl_local_28 = nl_local_16;
    (void)nl_local_28;
    const _Bool nl_local_29 = nl_local_27;
    (void)nl_local_29;
    const uint8_t nl_local_30 = nl_local_1.f1;
    (void)nl_local_30;
    const uint8_t nl_local_31 = nl_local_1.f0;
    (void)nl_local_31;
    printf("%ju,%ju,%ju,%ju,%ju,%ju\n", (uintmax_t)nl_local_16, (uintmax_t)nl_local_27, (uintmax_t)nl_local_28, (uintmax_t)nl_local_29, (uintmax_t)nl_local_30, (uintmax_t)nl_local_31);
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
