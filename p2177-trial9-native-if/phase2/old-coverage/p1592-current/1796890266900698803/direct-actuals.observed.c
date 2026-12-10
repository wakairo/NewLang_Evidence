#include <stdio.h>
/* NewLang source-owned quantity composition C17. */
#include <stddef.h>
#include <stdint.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_qty_fn_10(size_t nl_local_2)
{
    printf("CALL batch %zu\n", nl_local_2);
    _Static_assert(UINTMAX_C(6) != 0, "nonzero divisor");
    return nl_local_2 / ((size_t)UINTMAX_C(6));
}

static size_t nl_qty_fn_12(size_t nl_local_3)
{
    printf("CALL overflow %zu\n", nl_local_3);
    _Static_assert(UINTMAX_C(13) != 0, "nonzero divisor");
    return nl_local_3 % ((size_t)UINTMAX_C(13));
}

static size_t nl_qty_fn_13(size_t nl_local_7)
{
    printf("CALL rack %zu\n", nl_local_7);
    _Static_assert(UINTMAX_C(3) != 0, "nonzero divisor");
    return nl_local_7 / ((size_t)UINTMAX_C(3));
}

static void nl_qty_fn_11(void)
{
    size_t nl_local_1 = ((size_t)UINTMAX_C(173));
    printf("BIND order %zu\n", nl_local_1);
    (void)nl_local_1;
    size_t nl_local_4 = nl_qty_fn_12(nl_qty_fn_10(nl_local_1));
    printf("BIND left %zu\n", nl_local_4);
    (void)nl_local_4;
    size_t nl_local_8 = nl_qty_fn_13(nl_qty_fn_12(nl_qty_fn_10(((size_t)UINTMAX_C(446)))));
    printf("BIND stock %zu\n", nl_local_8);
    (void)nl_local_8;
    size_t nl_local_9 = nl_local_8;
    printf("BIND copied %zu\n", nl_local_9);
    (void)nl_local_9;
    size_t nl_local_10 = nl_local_9 % ((size_t)UINTMAX_C(2));
    printf("BIND parity %zu\n", nl_local_10);
    (void)nl_local_10;
    return;
}

int main(void)
{
    nl_qty_fn_11();
    return 0;
}
