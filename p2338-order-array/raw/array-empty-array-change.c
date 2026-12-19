#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
typedef struct { unsigned char empty; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 1 && _Alignof(nl_type_10) == 1, "NewLang Array target layout");
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    const nl_type_10 nl_array_2 = {0};
    const nl_type_10 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    size_t nl_loan_result_5;
    {
        const nl_type_10 *const nl_local_2 = &nl_local_1;
        (void)nl_local_2;
        const _Bool *const nl_span_8 = NULL;
        (void)nl_span_8;
        (void)(nl_span_8);
        nl_loan_result_5 = ((size_t)0);
    }
    const size_t nl_local_3 = nl_loan_result_5;
    (void)nl_local_3;
    const _Bool nl_binary_14 = nl_local_3 == ((size_t)UINTMAX_C(0));
    if (!(nl_binary_14)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
