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
        size_t *const nl_local_2 = &nl_local_1;
        (void)nl_local_2;
        const size_t nl_read_8 = *nl_local_2;
        const size_t nl_local_3 = nl_read_8;
        (void)nl_local_3;
        const size_t nl_binary_15 = nl_local_3 + ((size_t)UINTMAX_C(5));
        const size_t nl_incoming_11 = nl_binary_15;
        *nl_local_2 = nl_incoming_11;
        const size_t nl_incoming_17 = ((size_t)UINTMAX_C(13));
        const size_t nl_replace_old_17 = *nl_local_2;
        *nl_local_2 = nl_incoming_17;
        nl_loan_result_5 = nl_replace_old_17;
    }
    const size_t nl_local_4 = nl_loan_result_5;
    (void)nl_local_4;
    size_t nl_loan_result_22;
    {
        const size_t *const nl_local_5 = &nl_local_1;
        (void)nl_local_5;
        const size_t nl_read_25 = *nl_local_5;
        nl_loan_result_22 = nl_read_25;
    }
    const size_t nl_local_6 = nl_loan_result_22;
    (void)nl_local_6;
    const _Bool nl_binary_30 = nl_local_4 == ((size_t)UINTMAX_C(9));
    if (!(nl_binary_30)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_35 = nl_local_6 == ((size_t)UINTMAX_C(13));
    if (!(nl_binary_35)) {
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
