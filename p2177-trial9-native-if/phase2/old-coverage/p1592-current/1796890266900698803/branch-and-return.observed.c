#include <stdio.h>
/* NewLang source-owned quantity composition C17. */
#include <stddef.h>
#include <stdint.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_qty_fn_14(size_t nl_local_3)
{
    printf("CALL rack %zu\n", nl_local_3);
    _Static_assert(UINTMAX_C(3) != 0, "nonzero divisor");
    return nl_local_3 / ((size_t)UINTMAX_C(3));
}

static size_t nl_qty_fn_13(size_t nl_local_4)
{
    printf("CALL overflow %zu\n", nl_local_4);
    _Static_assert(UINTMAX_C(13) != 0, "nonzero divisor");
    return nl_local_4 % ((size_t)UINTMAX_C(13));
}

static size_t nl_qty_fn_10(size_t nl_local_2)
{
    printf("CALL batch %zu\n", nl_local_2);
    _Static_assert(UINTMAX_C(6) != 0, "nonzero divisor");
    return nl_local_2 / ((size_t)UINTMAX_C(6));
}

static size_t nl_qty_fn_15(size_t nl_local_1)
{
    printf("CALL through %zu\n", nl_local_1);
    size_t nl_if_5;
    _Bool nl_condition_5 = nl_local_1 < ((size_t)UINTMAX_C(150));
    printf("COND %u\n", (unsigned)nl_condition_5);
    if (nl_condition_5) {
        nl_if_5 = nl_local_1;
    } else {
        nl_if_5 = nl_qty_fn_14(nl_qty_fn_10(nl_local_1));
    }
    size_t nl_local_2 = nl_if_5;
    (void)nl_local_2;
    return nl_qty_fn_13(nl_qty_fn_14(nl_local_2));
}

static size_t nl_qty_fn_11(size_t nl_local_11)
{
    printf("CALL finish %zu\n", nl_local_11);
    return nl_qty_fn_14(nl_qty_fn_13(nl_qty_fn_10(nl_local_11)));
}

static void nl_qty_fn_12(void)
{
    size_t nl_local_5 = nl_qty_fn_15(((size_t)UINTMAX_C(139)));
    printf("BIND local %zu\n", nl_local_5);
    (void)nl_local_5;
    size_t nl_local_10 = nl_qty_fn_15(((size_t)UINTMAX_C(857)));
    printf("BIND remote %zu\n", nl_local_10);
    (void)nl_local_10;
    size_t nl_local_15 = nl_qty_fn_11(((size_t)UINTMAX_C(305)));
    printf("BIND last %zu\n", nl_local_15);
    (void)nl_local_15;
    size_t nl_local_16 = nl_local_10 % ((size_t)UINTMAX_C(5));
    printf("BIND residue %zu\n", nl_local_16);
    (void)nl_local_16;
    return;
}

int main(void)
{
    nl_qty_fn_12();
    return 0;
}
