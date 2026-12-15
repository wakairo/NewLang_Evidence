#include <inttypes.h>
#include <stdio.h>
#define main nl_original_main
/* NewLang source-owned quantity composition C17. */
#include <stddef.h>
#include <stdint.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_qty_fn_11(size_t nl_local_3)
{
    size_t nl_if_5;
    _Bool nl_condition_5 = nl_local_3 < ((size_t)UINTMAX_C(18446744073709551615));
    if (nl_condition_5) {
        const size_t nl_product_left = nl_local_3;
        const size_t nl_product_right = ((size_t)UINTMAX_C(0));
        nl_if_5 = nl_product_left * nl_product_right;
    } else {
        nl_if_5 = ((size_t)UINTMAX_C(0));
    }
    return nl_if_5;
}

static void nl_qty_fn_10(void)
{
    size_t nl_local_1 = ((size_t)UINTMAX_C(1));
    (void)nl_local_1;
    size_t nl_if_8;
    _Bool nl_condition_8 = nl_local_1 < ((size_t)UINTMAX_C(2));
    if (nl_condition_8) {
        nl_if_8 = ((size_t)UINTMAX_C(1023));
    } else {
        nl_if_8 = ((size_t)UINTMAX_C(1024));
    }
    size_t nl_local_2 = nl_if_8;
    (void)nl_local_2;
    size_t nl_local_4 = nl_qty_fn_11(nl_local_2);
    printf("caller=%zu\n", nl_local_4);
    (void)nl_local_4;
    size_t nl_local_5 = nl_local_4;
    (void)nl_local_5;
    (void)(nl_local_5);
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
    for (int i = 1; i < argc; ++i) {
        size_t n = (size_t)strtoumax(argv[i], NULL, 10);
        printf("%zu=%zu\n", n, nl_qty_fn_11(n));
    }
    return nl_original_main();
}
