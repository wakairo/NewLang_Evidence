/* NewLang source-owned quantity composition C17. */
#include <stddef.h>
#include <stdint.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_qty_fn_11(size_t nl_local_3)
{
    size_t nl_if_5;
    _Bool nl_condition_5 = nl_local_3 < ((size_t)UINTMAX_C(18446744073709551615));
    if (nl_condition_5) {
        size_t nl_local_4 = nl_local_3 + ((size_t)UINTMAX_C(1));
        (void)nl_local_4;
        nl_if_5 = nl_local_4;
    } else {
        nl_if_5 = nl_local_3;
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
        nl_if_8 = ((size_t)UINTMAX_C(18446744073709551614));
    } else {
        nl_if_8 = ((size_t)UINTMAX_C(18446744073709551615));
    }
    size_t nl_local_2 = nl_if_8;
    (void)nl_local_2;
    size_t nl_local_4 = nl_qty_fn_11(nl_local_2);
    (void)nl_local_4;
    size_t nl_if_18;
    _Bool nl_condition_18 = nl_local_4 < ((size_t)UINTMAX_C(18446744073709551615));
    if (nl_condition_18) {
        nl_if_18 = ((size_t)UINTMAX_C(7));
    } else {
        nl_if_18 = ((size_t)UINTMAX_C(9));
    }
    size_t nl_local_5 = nl_if_18;
    (void)nl_local_5;
    size_t nl_local_6 = nl_local_5;
    (void)nl_local_6;
    (void)(nl_local_6);
    return;
}

int main(void)
{
    nl_qty_fn_10();
    return 0;
}
