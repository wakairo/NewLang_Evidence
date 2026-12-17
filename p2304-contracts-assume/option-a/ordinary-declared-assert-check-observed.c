#include <stdlib.h>
/* NewLang source-owned quantity composition C17. */
#include <stddef.h>
#include <stdint.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_qty_fn_10(size_t nl_local_1)
{
    return nl_local_1;
}

static void nl_qty_fn_11(void)
{
    size_t nl_local_2 = nl_qty_fn_10(((size_t)UINTMAX_C(5)));
    if (nl_local_2 != 5) abort();
    (void)nl_local_2;
    (void)(nl_local_2);
    return;
}

int main(void)
{
    nl_qty_fn_11();
    return 0;
}
