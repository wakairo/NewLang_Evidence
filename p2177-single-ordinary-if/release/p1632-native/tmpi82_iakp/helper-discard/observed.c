#include <stdio.h>
/* NewLang source-owned quantity composition C17. */
#include <stddef.h>
#include <stdint.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_qty_fn_11(size_t nl_local_2)
{
    printf("CALL fold_groups %zu\n", nl_local_2);
    _Static_assert(UINTMAX_C(9) != 0, "nonzero divisor");
    return nl_local_2 / ((size_t)UINTMAX_C(9));
}

static size_t nl_qty_fn_10(_Bool nl_local_3, size_t nl_local_4)
{
    printf("CALL band %u %zu\n", (unsigned)nl_local_3, nl_local_4);
    (void)nl_local_3;
    (void)nl_local_4;
    (void)(nl_local_3);
    printf("DISCARD bool %u\n", (unsigned)nl_local_3);
    _Bool nl_local_5 = nl_local_3;
    (void)nl_local_5;
    size_t nl_if_8;
    _Bool nl_condition_8 = nl_local_5;
    printf("COND %u\n", (unsigned)nl_condition_8);
    if (nl_condition_8) {
        size_t nl_local_6 = nl_local_4 / ((size_t)UINTMAX_C(8));
        (void)nl_local_6;
        nl_if_8 = nl_local_6;
    } else {
        size_t nl_local_6 = nl_local_4 % ((size_t)UINTMAX_C(13));
        (void)nl_local_6;
        nl_if_8 = nl_local_6;
    }
    size_t nl_local_6 = nl_if_8;
    (void)nl_local_6;
    return nl_local_6;
}

static void nl_qty_fn_12(void)
{
    size_t nl_local_1 = ((size_t)UINTMAX_C(153));
    (void)nl_local_1;
    _Bool nl_actual_5_0 = nl_local_1 < ((size_t)UINTMAX_C(200));
    printf("ARG 0 bool %u\n", (unsigned)nl_actual_5_0);
    size_t nl_actual_5_1 = nl_qty_fn_11(nl_local_1);
    printf("ARG 1 usize %zu\n", nl_actual_5_1);
    size_t nl_local_7 = nl_qty_fn_10(nl_actual_5_0, nl_actual_5_1);
    printf("LOCAL first %zu\n", nl_local_7);
    (void)nl_local_7;
    _Bool nl_actual_13_0 = nl_local_7 == ((size_t)UINTMAX_C(3));
    printf("ARG 0 bool %u\n", (unsigned)nl_actual_13_0);
    size_t nl_actual_13_1 = nl_qty_fn_11(((size_t)UINTMAX_C(288)));
    printf("ARG 1 usize %zu\n", nl_actual_13_1);
    size_t nl_local_13 = nl_qty_fn_10(nl_actual_13_0, nl_actual_13_1);
    printf("LOCAL later %zu\n", nl_local_13);
    (void)nl_local_13;
    (void)(nl_local_7);
    printf("DISCARD usize %zu\n", nl_local_7);
    (void)(nl_local_13);
    printf("DISCARD usize %zu\n", nl_local_13);
    return;
}

int main(void)
{
    nl_qty_fn_12();
    return 0;
}
