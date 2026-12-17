#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_fn_10(const uint8_t nl_local_1);
static void nl_fn_11(void);

static size_t nl_fn_10(const uint8_t nl_local_1)
{
    (void)nl_local_1;
    size_t nl_local_2 = ((size_t)UINTMAX_C(2));
    (void)nl_local_2;
    const uint8_t nl_int_7_0 = nl_local_1;
    const uint8_t nl_int_7_1 = 7;
    const _Bool nl_binary_7 = (_Bool)((uintmax_t)nl_int_7_0 == (uintmax_t)nl_int_7_1);
    size_t nl_if_value_1_8;
    if (nl_binary_7) {
        {
            size_t *const nl_local_3 = &nl_local_2;
            (void)nl_local_3;
            const size_t nl_incoming_4 = ((size_t)UINTMAX_C(11));
            *nl_local_3 = nl_incoming_4;
        }
        nl_if_value_1_8 = ((size_t)UINTMAX_C(5));
    } else {
        for (;;) {
            continue;
        }
    }
    const size_t nl_local_4 = nl_if_value_1_8;
    (void)nl_local_4;
    size_t nl_loan_result_21;
    {
        const size_t *const nl_local_5 = &nl_local_2;
        (void)nl_local_5;
        const size_t nl_read_24 = *nl_local_5;
        nl_loan_result_21 = nl_read_24;
    }
    const size_t nl_local_6 = nl_loan_result_21;
    (void)nl_local_6;
    const _Bool nl_binary_29 = nl_local_4 == ((size_t)UINTMAX_C(5));
    if (!(nl_binary_29)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return nl_local_6;
}

static void nl_fn_11(void)
{
    const uint8_t nl_actual_2_0 = 7;
    const size_t nl_call_2 = nl_fn_10(nl_actual_2_0);
    const size_t nl_local_7 = nl_call_2;
    (void)nl_local_7;
    const _Bool nl_binary_8 = nl_local_7 == ((size_t)UINTMAX_C(11));
    if (!(nl_binary_8)) {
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
