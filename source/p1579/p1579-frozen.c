/* NewLang source-owned quantity composition C17. */
#include <stddef.h>
#include <stdint.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_qty_fn_10(size_t nl_local_1)
{
    size_t nl_local_2 = nl_local_1 / ((size_t)UINTMAX_C(3));
    (void)nl_local_2;
    return nl_local_2 + ((size_t)UINTMAX_C(2));
}

static void nl_qty_fn_11(void)
{
    size_t nl_local_3 = nl_qty_fn_10(((size_t)UINTMAX_C(92)));
    (void)nl_local_3;
    return;
}

int main(void)
{
    nl_qty_fn_11();
    return 0;
}
