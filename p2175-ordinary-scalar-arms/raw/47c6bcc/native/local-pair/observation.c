#include <stdint.h>
#include <stdio.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
typedef struct { uint8_t f0; uint8_t f1; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 1, "NewLang nominal field layout");
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    const _Bool nl_binary_4 = ((size_t)UINTMAX_C(3)) < ((size_t)UINTMAX_C(7));
    const _Bool nl_local_1 = nl_binary_4;
    (void)nl_local_1;
    const _Bool nl_binary_9 = ((size_t)UINTMAX_C(7)) < ((size_t)UINTMAX_C(3));
    const _Bool nl_local_2 = nl_binary_9;
    (void)nl_local_2;
    const uint8_t nl_member_14 = 5;
    const uint8_t nl_member_16 = 13;
    const nl_type_10 nl_product_12 = { .f0 = nl_member_14, .f1 = nl_member_16, };
    const nl_type_10 nl_local_3 = nl_product_12;
    (void)nl_local_3;
    nl_type_10 nl_if_value_1_20;
    if (nl_local_1) {
        nl_if_value_1_20 = nl_local_3;
    } else {
        const uint8_t nl_member_4 = 13;
        const uint8_t nl_member_6 = 91;
        const nl_type_10 nl_product_2 = { .f1 = nl_member_4, .f0 = nl_member_6, };
        nl_if_value_1_20 = nl_product_2;
    }
    const nl_type_10 nl_local_4 = nl_if_value_1_20;
    (void)nl_local_4;
    nl_type_10 nl_if_value_1_24;
    if (nl_local_2) {
        nl_if_value_1_24 = nl_local_3;
    } else {
        const uint8_t nl_member_4 = 91;
        const uint8_t nl_member_6 = 13;
        const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
        nl_if_value_1_24 = nl_product_2;
    }
    const nl_type_10 nl_local_5 = nl_if_value_1_24;
    (void)nl_local_5;
    const nl_type_10 nl_pattern_28 = nl_local_4;
    const uint8_t nl_local_6 = nl_pattern_28.f0;
    (void)nl_local_6;
    const uint8_t nl_local_7 = nl_pattern_28.f1;
    (void)nl_local_7;
    const uint8_t nl_local_8 = nl_local_5.f0;
    (void)nl_local_8;
    const uint8_t nl_local_9 = nl_local_5.f1;
    (void)nl_local_9;
    const uint8_t nl_local_10 = nl_local_3.f0;
    (void)nl_local_10;
    printf("%ju,%ju,%ju,%ju,%ju,%ju,%ju\n", (uintmax_t)nl_local_1, (uintmax_t)nl_local_2, (uintmax_t)nl_local_6, (uintmax_t)nl_local_7, (uintmax_t)nl_local_8, (uintmax_t)nl_local_9, (uintmax_t)nl_local_10);
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
