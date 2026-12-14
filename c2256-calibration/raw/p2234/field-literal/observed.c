#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
typedef struct { size_t f0; size_t f1; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 16 && _Alignof(nl_type_10) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 8, "NewLang nominal field layout");
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    const size_t nl_member_4 = ((size_t)UINTMAX_C(62400));
    const size_t nl_member_6 = ((size_t)UINTMAX_C(200));
    const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    const nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const size_t nl_left_11 = nl_local_1.f0;
    const size_t nl_binary_11 = nl_left_11 / ((size_t)UINTMAX_C(200));
    const size_t nl_local_2 = nl_binary_11;
    if (nl_local_2 != 312) abort();
    (void)nl_local_2;
    (void)nl_local_2;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
