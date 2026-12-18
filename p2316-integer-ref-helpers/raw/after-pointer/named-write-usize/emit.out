#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static void nl_fn_13(size_t *const nl_local_4, const size_t nl_local_5);
static size_t nl_fn_10(size_t *const nl_local_6, const size_t nl_local_7);
static size_t nl_fn_12(const size_t nl_local_10, const size_t nl_local_11);
static void nl_fn_11(void);

static void nl_fn_13(size_t *const nl_local_4, const size_t nl_local_5)
{
    (void)nl_local_4;
    (void)nl_local_5;
    const size_t nl_incoming_2 = nl_local_5;
    *nl_local_4 = nl_incoming_2;
    return;
}

static size_t nl_fn_10(size_t *const nl_local_6, const size_t nl_local_7)
{
    (void)nl_local_6;
    (void)nl_local_7;
    const size_t nl_incoming_2 = nl_local_7;
    const size_t nl_replace_old_2 = *nl_local_6;
    *nl_local_6 = nl_incoming_2;
    return nl_replace_old_2;
}

static size_t nl_fn_12(const size_t nl_local_10, const size_t nl_local_11)
{
    (void)nl_local_10;
    (void)nl_local_11;
    const _Bool nl_binary_4 = nl_local_10 == ((size_t)UINTMAX_C(31));
    size_t nl_if_value_1_5;
    if (nl_binary_4) {
        nl_if_value_1_5 = nl_local_11;
    } else {
        nl_if_value_1_5 = ((size_t)UINTMAX_C(0));
    }
    return nl_if_value_1_5;
}

static void nl_fn_11(void)
{
    size_t nl_local_1 = ((size_t)UINTMAX_C(19));
    (void)nl_local_1;
    const size_t nl_local_2 = ((size_t)UINTMAX_C(73));
    (void)nl_local_2;
    size_t nl_loan_result_8;
    {
        size_t *const nl_local_3 = &nl_local_1;
        (void)nl_local_3;
        size_t *const nl_actual_10_0 = nl_local_3;
        const size_t nl_actual_10_1 = ((size_t)UINTMAX_C(31));
        nl_fn_13(nl_actual_10_0, nl_actual_10_1);
        size_t *const nl_actual_15_0 = nl_local_3;
        const size_t nl_actual_15_1 = ((size_t)UINTMAX_C(47));
        const size_t nl_call_15 = nl_fn_10(nl_actual_15_0, nl_actual_15_1);
        const size_t nl_actual_14_0 = nl_call_15;
        size_t *const nl_actual_18_0 = nl_local_3;
        const size_t nl_actual_18_1 = ((size_t)UINTMAX_C(59));
        const size_t nl_call_18 = nl_fn_10(nl_actual_18_0, nl_actual_18_1);
        const size_t nl_actual_14_1 = nl_call_18;
        const size_t nl_call_14 = nl_fn_12(nl_actual_14_0, nl_actual_14_1);
        nl_loan_result_8 = nl_call_14;
    }
    const size_t nl_local_12 = nl_loan_result_8;
    (void)nl_local_12;
    const _Bool nl_binary_25 = nl_local_12 == ((size_t)UINTMAX_C(47));
    if (!(nl_binary_25)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_30 = nl_local_1 == ((size_t)UINTMAX_C(59));
    if (!(nl_binary_30)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_35 = nl_local_2 == ((size_t)UINTMAX_C(73));
    if (!(nl_binary_35)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
