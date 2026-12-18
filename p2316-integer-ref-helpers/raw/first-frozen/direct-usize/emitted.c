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
    size_t nl_local_1 = ((size_t)UINTMAX_C(19));
    (void)nl_local_1;
    const size_t nl_local_2 = ((size_t)UINTMAX_C(73));
    (void)nl_local_2;
    size_t nl_loan_result_8;
    {
        const size_t *const nl_local_3 = &nl_local_1;
        (void)nl_local_3;
        const size_t nl_read_11 = *nl_local_3;
        nl_loan_result_8 = nl_read_11;
    }
    const size_t nl_local_4 = nl_loan_result_8;
    (void)nl_local_4;
    size_t nl_loan_result_14;
    {
        size_t *const nl_local_5 = &nl_local_1;
        (void)nl_local_5;
        const size_t nl_incoming_16 = ((size_t)UINTMAX_C(41));
        *nl_local_5 = nl_incoming_16;
        const size_t nl_incoming_20 = ((size_t)UINTMAX_C(57));
        const size_t nl_replace_old_20 = *nl_local_5;
        *nl_local_5 = nl_incoming_20;
        nl_loan_result_14 = nl_replace_old_20;
    }
    const size_t nl_local_6 = nl_loan_result_14;
    (void)nl_local_6;
    size_t nl_loan_result_25;
    {
        const size_t *const nl_local_7 = &nl_local_1;
        (void)nl_local_7;
        const size_t nl_read_28 = *nl_local_7;
        nl_loan_result_25 = nl_read_28;
    }
    const size_t nl_local_8 = nl_loan_result_25;
    (void)nl_local_8;
    const _Bool nl_binary_33 = nl_local_4 == ((size_t)UINTMAX_C(19));
    if (!(nl_binary_33)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_38 = nl_local_6 == ((size_t)UINTMAX_C(41));
    if (!(nl_binary_38)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_43 = nl_local_8 == ((size_t)UINTMAX_C(57));
    if (!(nl_binary_43)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_48 = nl_local_1 == ((size_t)UINTMAX_C(57));
    if (!(nl_binary_48)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_53 = nl_local_2 == ((size_t)UINTMAX_C(73));
    if (!(nl_binary_53)) {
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
