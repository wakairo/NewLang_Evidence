#include <stdio.h>
/* NewLang source-owned quantity composition C17. */
#include <stddef.h>
#include <stdint.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_qty_fn_11(size_t nl_local_3, _Bool nl_local_4)
{
    printf("CALL packed %zu %u\n", nl_local_3, (unsigned)nl_local_4);
    (void)nl_local_3;
    (void)nl_local_4;
    size_t nl_if_3;
    _Bool nl_condition_3 = nl_local_4;
    printf("COND %u\n", (unsigned)nl_condition_3);
    if (nl_condition_3) {
        size_t nl_local_5 = nl_local_3 / ((size_t)UINTMAX_C(8));
        (void)nl_local_5;
        nl_if_3 = nl_local_5;
    } else {
        size_t nl_local_5 = nl_local_3 % ((size_t)UINTMAX_C(13));
        (void)nl_local_5;
        nl_if_3 = nl_local_5;
    }
    size_t nl_local_5 = nl_if_3;
    (void)nl_local_5;
    return nl_local_5;
}

static void nl_qty_fn_10(void)
{
    size_t nl_local_1 = ((size_t)UINTMAX_C(101));
    (void)nl_local_1;
    _Bool nl_local_2 = nl_local_1 < ((size_t)UINTMAX_C(120));
    (void)nl_local_2;
    (void)(nl_local_2);
    printf("DISCARD bool %u\n", (unsigned)nl_local_2);
    size_t nl_actual_12_0 = nl_local_1;
    printf("ARG 0 usize %zu\n", nl_actual_12_0);
    _Bool nl_actual_12_1 = nl_local_2;
    printf("ARG 1 bool %u\n", (unsigned)nl_actual_12_1);
    size_t nl_local_6 = nl_qty_fn_11(nl_actual_12_0, nl_actual_12_1);
    printf("LOCAL packed_count %zu\n", nl_local_6);
    (void)nl_local_6;
    _Bool nl_local_7 = nl_local_6 == ((size_t)UINTMAX_C(11));
    (void)nl_local_7;
    _Bool nl_local_8 = nl_local_7;
    (void)nl_local_8;
    (void)(nl_local_8);
    printf("DISCARD bool %u\n", (unsigned)nl_local_8);
    size_t nl_actual_27_0 = nl_local_1;
    printf("ARG 0 usize %zu\n", nl_actual_27_0);
    _Bool nl_actual_27_1 = nl_local_8;
    printf("ARG 1 bool %u\n", (unsigned)nl_actual_27_1);
    size_t nl_local_12 = nl_qty_fn_11(nl_actual_27_0, nl_actual_27_1);
    printf("LOCAL leftovers %zu\n", nl_local_12);
    (void)nl_local_12;
    size_t nl_local_13 = nl_local_12 % ((size_t)UINTMAX_C(3));
    printf("LOCAL audit %zu\n", nl_local_13);
    (void)nl_local_13;
    (void)(nl_local_13);
    printf("DISCARD usize %zu\n", nl_local_13);
    return;
}

int main(void)
{
    nl_qty_fn_10();
    return 0;
}
