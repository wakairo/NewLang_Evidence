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
typedef struct { size_t f0; uint8_t f1; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 16 && _Alignof(nl_type_10) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 8, "NewLang nominal field layout");
typedef struct { uint8_t f0; uint8_t f1; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 2 && _Alignof(nl_type_11) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 1, "NewLang nominal field layout");
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    const uint8_t nl_local_1 = 173;
    (void)nl_local_1;
    const uint8_t nl_local_2 = (uint8_t)nl_local_1;
    (void)nl_local_2;
    const uint8_t nl_member_11 = 31;
    const uint8_t nl_member_13 = nl_local_2;
    const nl_type_11 nl_product_9 = { .f1 = nl_member_11, .f0 = nl_member_13, };
    const nl_type_11 nl_local_3 = nl_product_9;
    (void)nl_local_3;
    const uint8_t nl_local_4 = 73;
    (void)nl_local_4;
    const uint8_t nl_member_21 = nl_local_4;
    const size_t nl_member_23 = ((size_t)UINTMAX_C(513));
    const nl_type_10 nl_product_19 = { .f1 = nl_member_21, .f0 = nl_member_23, };
    const nl_type_10 nl_local_5 = nl_product_19;
    (void)nl_local_5;
    const uint8_t nl_member_28 = nl_local_4;
    const size_t nl_member_30 = ((size_t)UINTMAX_C(513));
    const nl_type_10 nl_product_26 = { .f1 = nl_member_28, .f0 = nl_member_30, };
    const nl_type_10 nl_local_6 = nl_product_26;
    (void)nl_local_6;
    const nl_type_10 nl_pattern_34 = nl_local_5;
    const uint8_t nl_local_7 = nl_pattern_34.f1;
    (void)nl_local_7;
    const size_t nl_local_8 = nl_pattern_34.f0;
    (void)nl_local_8;
    const uint8_t nl_local_9 = nl_local_7;
    (void)nl_local_9;
    const size_t nl_local_10 = nl_local_8;
    (void)nl_local_10;
    printf("%ju,%ju,%ju,%ju,%ju,%ju,%ju\n", (uintmax_t)nl_local_1, (uintmax_t)nl_local_2, (uintmax_t)nl_local_4, (uintmax_t)nl_local_7, (uintmax_t)nl_local_8, (uintmax_t)nl_local_9, (uintmax_t)nl_local_10);
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
