#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_fn_10(const size_t nl_local_7, const size_t nl_local_8);
static void nl_fn_11(void);

static size_t nl_fn_10(const size_t nl_local_7, const size_t nl_local_8)
{
    (void)nl_local_7;
    (void)nl_local_8;
    const _Bool nl_binary_4 = nl_local_7 == ((size_t)UINTMAX_C(8));
    size_t nl_if_value_1_5;
    if (nl_binary_4) {
        nl_if_value_1_5 = nl_local_8;
    } else {
        nl_if_value_1_5 = ((size_t)UINTMAX_C(99));
    }
    return nl_if_value_1_5;
}

static void nl_fn_11(void)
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
        size_t *const nl_local_5 = nl_local_4;
        (void)nl_local_5;
        size_t nl_block_result_18;
        {
            const size_t nl_incoming_19 = ((size_t)UINTMAX_C(8));
            *nl_local_5 = nl_incoming_19;
            nl_block_result_18 = ((size_t)UINTMAX_C(9));
        }
        const size_t nl_incoming_16 = nl_block_result_18;
        const size_t nl_replace_old_16 = *nl_local_4;
        *nl_local_4 = nl_incoming_16;
        const size_t nl_local_6 = nl_replace_old_16;
        (void)nl_local_6;
        const size_t nl_actual_26_0 = nl_local_6;
        const size_t nl_read_29 = *nl_local_5;
        const size_t nl_actual_26_1 = nl_read_29;
        const size_t nl_call_26 = nl_fn_10(nl_actual_26_0, nl_actual_26_1);
        nl_loan_result_11 = nl_call_26;
    }
    const size_t nl_local_9 = nl_loan_result_11;
    (void)nl_local_9;
    size_t nl_loan_result_32;
    {
        const size_t *const nl_local_10 = &nl_local_1;
        (void)nl_local_10;
        const size_t *const nl_local_11 = nl_local_10;
        (void)nl_local_11;
        const size_t nl_read_38 = *nl_local_11;
        nl_loan_result_32 = nl_read_38;
    }
    const size_t nl_local_12 = nl_loan_result_32;
    (void)nl_local_12;
    const _Bool nl_binary_43 = nl_local_3 == ((size_t)UINTMAX_C(4));
    if (!(nl_binary_43)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_48 = nl_local_9 == ((size_t)UINTMAX_C(9));
    if (!(nl_binary_48)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_53 = nl_local_12 == ((size_t)UINTMAX_C(9));
    if (!(nl_binary_53)) {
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
