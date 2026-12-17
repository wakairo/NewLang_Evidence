#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static void nl_fn_10(void);

static void nl_fn_10(void)
{
    size_t nl_local_1 = ((size_t)UINTMAX_C(4));
    (void)nl_local_1;
    size_t nl_loan_result_5;
    {
        const size_t *const nl_local_2 = &nl_local_1;
        (void)nl_local_2;
        const size_t nl_read_8 = *nl_local_2;
        nl_loan_result_5 = nl_read_8;
    }
    const size_t nl_local_3 = nl_loan_result_5;
    (void)nl_local_3;
    size_t nl_loan_result_11;
    {
        size_t *const nl_local_4 = &nl_local_1;
        (void)nl_local_4;
        const size_t nl_incoming_13 = ((size_t)UINTMAX_C(9));
        const size_t nl_replace_old_13 = *nl_local_4;
        *nl_local_4 = nl_incoming_13;
        nl_loan_result_11 = nl_replace_old_13;
    }
    const size_t nl_local_5 = nl_loan_result_11;
    (void)nl_local_5;
    size_t nl_loan_result_18;
    {
        const size_t *const nl_local_6 = &nl_local_1;
        (void)nl_local_6;
        const size_t nl_read_21 = *nl_local_6;
        nl_loan_result_18 = nl_read_21;
    }
    const size_t nl_local_7 = nl_loan_result_18;
    (void)nl_local_7;
    const _Bool nl_binary_26 = nl_local_3 == ((size_t)UINTMAX_C(4));
    if (!(nl_binary_26)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_31 = nl_local_5 == ((size_t)UINTMAX_C(4));
    if (!(nl_binary_31)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_36 = nl_local_7 == ((size_t)UINTMAX_C(9));
    if (!(nl_binary_36)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
