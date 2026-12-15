#include <inttypes.h>
#include <stdio.h>
#define main nl_original_main
/* NewLang source-owned guarded quantity C17. */
#include <stddef.h>
#include <stdint.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_qty_fn_11(size_t nl_local_1)
{
    if (nl_local_1 < ((size_t)UINTMAX_C(1024))) {
        size_t nl_local_2 = nl_local_1 + ((size_t)UINTMAX_C(64));
        return nl_local_2;
    } else {
        return nl_local_1;
    }
}

static size_t nl_qty_fn_10(void)
{
    size_t nl_local_2 = nl_qty_fn_11(((size_t)UINTMAX_C(8)));
    size_t nl_local_3 = nl_local_2;
    return nl_local_3;
}

int main(void)
{
    (void)nl_qty_fn_10();
    return 0;
}

#undef main
int main(int argc, char **argv)
{
    for (int i = 1; i < argc; ++i) {
        size_t n = (size_t)strtoumax(argv[i], NULL, 10);
        printf("%zu=%zu\n", n, nl_qty_fn_11(n));
    }
    printf("caller=%zu\n", nl_qty_fn_10());
    return 0;
}
