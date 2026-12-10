#include <stdio.h>
/* NewLang source-owned quantity composition C17. */
#include <stddef.h>
#include <stdint.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_qty_fn_11(size_t nl_local_1)
{
    printf("CALL overflow %zu\n", nl_local_1);
    _Static_assert(UINTMAX_C(13) != 0, "nonzero divisor");
    return nl_local_1 % ((size_t)UINTMAX_C(13));
}

static void nl_qty_fn_10(void)
{
    size_t nl_local_2 = nl_qty_fn_11(((size_t)UINTMAX_C(137)) / ((size_t)UINTMAX_C(6)));
    printf("BIND result %zu\n", nl_local_2);
    (void)nl_local_2;
    return;
}

int main(void)
{
    nl_qty_fn_10();
    return 0;
}
