#include <inttypes.h>
#include <stdio.h>
#define main nl_original_main
/* NewLang source-owned quantity composition C17. */
#include <stddef.h>
#include <stdint.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_qty_fn_11(void)
{
    size_t nl_local_1 = ((size_t)UINTMAX_C(8));
    (void)nl_local_1;
    const size_t nl_product_left = nl_local_1;
    const size_t nl_product_right = ((size_t)UINTMAX_C(64));
    return nl_product_left * nl_product_right;
}

static void nl_qty_fn_10(void)
{
    size_t nl_local_2 = nl_qty_fn_11();
    printf("caller=%zu\n", nl_local_2);
    (void)nl_local_2;
    (void)(nl_local_2);
    return;
}

int main(void)
{
    nl_qty_fn_10();
    return 0;
}

#undef main
int main(int argc, char **argv)
{
    (void)argc;
    (void)argv;
    return nl_original_main();
}
