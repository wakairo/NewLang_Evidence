#include <stdio.h>
/* NewLang source-owned quantity composition C17. */
#include <stddef.h>
#include <stdint.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static void nl_qty_fn_10(void)
{
    size_t nl_local_1 = ((size_t)UINTMAX_C(23));
    (void)nl_local_1;
    size_t nl_local_2 = ((size_t)UINTMAX_C(4));
    (void)nl_local_2;
    size_t nl_if_11;
    _Bool nl_condition_11 = nl_local_2 < nl_local_1;
    if (nl_condition_11) {
        nl_if_11 = nl_local_1 / ((size_t)UINTMAX_C(4));
    } else {
        nl_if_11 = nl_local_1 % ((size_t)UINTMAX_C(4));
    }
    size_t nl_local_3 = nl_if_11;
    (void)nl_local_3;
    size_t nl_if_17;
    _Bool nl_condition_17 = nl_local_1 < nl_local_2;
    if (nl_condition_17) {
        nl_if_17 = nl_local_1 / ((size_t)UINTMAX_C(4));
    } else {
        nl_if_17 = nl_local_1 % ((size_t)UINTMAX_C(4));
    }
    size_t nl_local_4 = nl_if_17;
    (void)nl_local_4;
    size_t nl_local_5 = nl_local_3;
    (void)nl_local_5;
    printf("%zu,%zu,%zu,%zu,%zu\n", nl_local_3, nl_local_4, nl_local_5, nl_local_1, nl_local_2);
    return;
}

int main(void)
{
    nl_qty_fn_10();
    return 0;
}
