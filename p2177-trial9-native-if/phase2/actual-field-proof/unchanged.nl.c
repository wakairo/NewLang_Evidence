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
static uint8_t nl_fn_11(const _Bool nl_local_4);
static void nl_fn_10(void);

static uint8_t nl_fn_11(const _Bool nl_local_4)
{
    (void)nl_local_4;
    const uint8_t nl_member_4 = 23;
    const uint8_t nl_member_6 = 83;
    const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    const nl_type_10 nl_local_5 = nl_product_2;
    (void)nl_local_5;
    uint8_t nl_if_value_1_10;
    if (nl_local_4) {
        nl_if_value_1_10 = nl_local_5.f0;
    } else {
        nl_if_value_1_10 = nl_local_5.f0;
    }
    const uint8_t nl_local_6 = nl_if_value_1_10;
    (void)nl_local_6;
    const uint8_t nl_local_7 = nl_local_5.f1;
    (void)nl_local_7;
    (void)nl_local_7;
    return nl_local_6;
}

static void nl_fn_10(void)
{
    const size_t nl_local_1 = ((size_t)UINTMAX_C(4));
    (void)nl_local_1;
    const size_t nl_local_2 = ((size_t)UINTMAX_C(10));
    (void)nl_local_2;
    const _Bool nl_binary_10 = nl_local_1 < nl_local_2;
    const _Bool nl_local_3 = nl_binary_10;
    (void)nl_local_3;
    const _Bool nl_actual_13_0 = nl_local_3;
    const uint8_t nl_call_13 = nl_fn_11(nl_actual_13_0);
    (void)nl_call_13;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
