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
typedef struct { size_t elements[3]; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 24 && _Alignof(nl_type_10) == 8, "NewLang Array target layout");
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    const size_t nl_element_3 = ((size_t)UINTMAX_C(9));
    const size_t nl_element_4 = ((size_t)UINTMAX_C(41));
    const size_t nl_element_5 = ((size_t)UINTMAX_C(21));
    const nl_type_10 nl_array_2 = { .elements = { nl_element_3, nl_element_4, nl_element_5, } };
    const nl_type_10 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    size_t nl_loan_result_8;
    {
        const nl_type_10 *const nl_local_2 = &nl_local_1;
        (void)nl_local_2;
        const size_t *const nl_span_11 = (nl_local_2)->elements;
        (void)nl_span_11;
        const size_t *const nl_local_3 = nl_span_11;
        (void)nl_local_3;
        (void)(nl_local_3);
        const size_t nl_local_4 = ((size_t)3);
        (void)nl_local_4;
        (void)(((size_t)UINTMAX_C(0)));
        const size_t *const nl_span_21 = NULL;
        (void)nl_span_21;
        const size_t *const nl_local_5 = nl_span_21;
        (void)nl_local_5;
        (void)(nl_local_5);
        nl_loan_result_8 = ((size_t)0);
    }
    const size_t nl_local_6 = nl_loan_result_8;
    (void)nl_local_6;
    const _Bool nl_binary_30 = nl_local_6 == ((size_t)UINTMAX_C(0));
    if (!(nl_binary_30)) {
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
