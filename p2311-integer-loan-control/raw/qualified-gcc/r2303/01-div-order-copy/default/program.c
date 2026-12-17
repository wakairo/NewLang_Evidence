#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_fn_10(const size_t nl_local_3, const size_t nl_local_4);
static void nl_fn_12(const size_t nl_local_8, const size_t nl_local_9);
static void nl_fn_11(void);

static size_t nl_fn_10(const size_t nl_local_3, const size_t nl_local_4)
{
    (void)nl_local_3;
    (void)nl_local_4;
    const _Bool nl_binary_4 = nl_local_3 == ((size_t)UINTMAX_C(95));
    size_t nl_if_value_1_5;
    if (nl_binary_4) {
        nl_if_value_1_5 = nl_local_4;
    } else {
        nl_if_value_1_5 = ((size_t)UINTMAX_C(1));
    }
    return nl_if_value_1_5;
}

static void nl_fn_12(const size_t nl_local_8, const size_t nl_local_9)
{
    (void)nl_local_8;
    (void)nl_local_9;
    const _Bool nl_binary_4 = nl_local_8 == nl_local_9;
    if (nl_binary_4) {
    } else {
        for (;;) {
            continue;
        }
    }
    return;
}

static void nl_fn_11(void)
{
    size_t nl_local_1 = ((size_t)UINTMAX_C(95));
    (void)nl_local_1;
    size_t nl_loan_result_5;
    {
        size_t *const nl_local_2 = &nl_local_1;
        (void)nl_local_2;
        const size_t nl_incoming_8 = ((size_t)UINTMAX_C(12));
        const size_t nl_replace_old_8 = *nl_local_2;
        *nl_local_2 = nl_incoming_8;
        const size_t nl_actual_7_0 = nl_replace_old_8;
        const size_t nl_incoming_11 = ((size_t)UINTMAX_C(0));
        const size_t nl_replace_old_11 = *nl_local_2;
        *nl_local_2 = nl_incoming_11;
        const size_t nl_actual_7_1 = nl_replace_old_11;
        const size_t nl_call_7 = nl_fn_10(nl_actual_7_0, nl_actual_7_1);
        nl_loan_result_5 = nl_call_7;
    }
    const size_t nl_local_5 = nl_loan_result_5;
    (void)nl_local_5;
    const _Bool nl_binary_18 = nl_local_5 != ((size_t)UINTMAX_C(0));
    if (!(nl_binary_18)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const size_t nl_local_6 = nl_local_5;
    (void)nl_local_6;
    const size_t nl_binary_26 = ((size_t)UINTMAX_C(95)) / nl_local_6;
    const size_t nl_local_7 = nl_binary_26;
    (void)nl_local_7;
    const size_t nl_actual_29_0 = nl_local_7;
    const size_t nl_actual_29_1 = ((size_t)UINTMAX_C(7));
    nl_fn_12(nl_actual_29_0, nl_actual_29_1);
    const size_t nl_actual_33_0 = nl_local_1;
    const size_t nl_actual_33_1 = ((size_t)UINTMAX_C(0));
    nl_fn_12(nl_actual_33_0, nl_actual_33_1);
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
