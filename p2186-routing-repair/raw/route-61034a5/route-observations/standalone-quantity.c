/* NewLang source-owned quantity composition C17. */
#include <stddef.h>
#include <stdint.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_qty_fn_11(void)
{
    size_t nl_local_1 = ((size_t)UINTMAX_C(37));
    (void)nl_local_1;
    const size_t nl_product_left = nl_local_1;
    const size_t nl_product_right = ((size_t)UINTMAX_C(29));
    size_t nl_local_2 = nl_product_left * nl_product_right;
    (void)nl_local_2;
    return nl_local_2 / ((size_t)UINTMAX_C(31));
}

static void nl_qty_fn_10(void)
{
    size_t nl_local_3 = nl_qty_fn_11();
    (void)nl_local_3;
    size_t nl_local_4 = nl_local_3;
    (void)nl_local_4;
    (void)(nl_local_4);
    return;
}

int main(void)
{
    nl_qty_fn_10();
    return 0;
}
