#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_fn_11(const size_t *const nl_local_4);
static void nl_fn_10(void);

static size_t nl_fn_11(const size_t *const nl_local_4)
{
    (void)nl_local_4;
    const size_t *const nl_local_5 = nl_local_4;
    (void)nl_local_5;
    const size_t nl_read_6 = *nl_local_5;
    return nl_read_6;
}

static void nl_fn_10(void)
{
    const size_t nl_local_1 = ((size_t)UINTMAX_C(19));
    (void)nl_local_1;
    const size_t nl_local_2 = ((size_t)UINTMAX_C(73));
    (void)nl_local_2;
    size_t nl_loan_result_8;
    {
        const size_t *const nl_local_3 = &nl_local_1;
        (void)nl_local_3;
        const size_t *const nl_actual_10_0 = nl_local_3;
        const size_t nl_call_10 = nl_fn_11(nl_actual_10_0);
        nl_loan_result_8 = nl_call_10;
    }
    const size_t nl_local_6 = nl_loan_result_8;
    (void)nl_local_6;
    const _Bool nl_binary_16 = nl_local_6 == ((size_t)UINTMAX_C(19));
    if (!(nl_binary_16)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_21 = nl_local_1 == ((size_t)UINTMAX_C(19));
    if (!(nl_binary_21)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_26 = nl_local_2 == ((size_t)UINTMAX_C(73));
    if (!(nl_binary_26)) {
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
