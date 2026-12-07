#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
_Static_assert(sizeof(_Bool) == 1 && _Alignof(_Bool) == 1, "NewLang bool target layout");
typedef struct { uint8_t f0; size_t f1; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 16 && _Alignof(nl_type_10) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 8, "NewLang nominal field layout");
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    const size_t nl_local_1 = ((size_t)UINTMAX_C(300));
    (void)nl_local_1;
    const size_t nl_member_7 = nl_local_1;
    const uint8_t nl_member_9 = 19;
    const nl_type_10 nl_product_5 = { .f1 = nl_member_7, .f0 = nl_member_9, };
    const nl_type_10 nl_local_2 = nl_product_5;
    (void)nl_local_2;
    const nl_type_10 nl_pattern_13 = nl_local_2;
    const uint8_t nl_local_3 = nl_pattern_13.f0;
    (void)nl_local_3;
    const size_t nl_local_4 = nl_pattern_13.f1;
    (void)nl_local_4;
    const uint8_t nl_local_5 = nl_local_3;
    (void)nl_local_5;
    const size_t nl_local_6 = nl_local_4;
    (void)nl_local_6;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
