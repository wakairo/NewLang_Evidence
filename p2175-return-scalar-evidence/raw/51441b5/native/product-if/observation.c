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
typedef struct { size_t f0; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 8 && _Alignof(nl_type_10) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
static nl_type_10 nl_fn_10(const nl_type_10 nl_local_2, const nl_type_10 nl_local_3, const _Bool nl_local_4);
static void nl_fn_11(void);

static nl_type_10 nl_fn_10(const nl_type_10 nl_local_2, const nl_type_10 nl_local_3, const _Bool nl_local_4)
{
    (void)nl_local_2;
    (void)nl_local_3;
    (void)nl_local_4;
    nl_type_10 nl_if_value_1_3;
    if (nl_local_4) {
        nl_if_value_1_3 = nl_local_2;
    } else {
        nl_if_value_1_3 = nl_local_3;
    }
    return nl_if_value_1_3;
}

static void nl_fn_11(void)
{
    const _Bool nl_binary_4 = ((size_t)UINTMAX_C(5)) > ((size_t)UINTMAX_C(3));
    const _Bool nl_local_1 = nl_binary_4;
    (void)nl_local_1;
    const size_t nl_member_10 = ((size_t)UINTMAX_C(15));
    const nl_type_10 nl_product_8 = { .f0 = nl_member_10, };
    const nl_type_10 nl_actual_7_0 = nl_product_8;
    const size_t nl_member_13 = ((size_t)UINTMAX_C(89));
    const nl_type_10 nl_product_11 = { .f0 = nl_member_13, };
    const nl_type_10 nl_actual_7_1 = nl_product_11;
    const _Bool nl_actual_7_2 = nl_local_1;
    const nl_type_10 nl_call_7 = nl_fn_10(nl_actual_7_0, nl_actual_7_1, nl_actual_7_2);
    const nl_type_10 nl_local_5 = nl_call_7;
    (void)nl_local_5;
    const size_t nl_local_6 = nl_local_5.f0;
    (void)nl_local_6;
    printf("%ju,%ju\n", (uintmax_t)nl_local_1, (uintmax_t)nl_local_6);
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
