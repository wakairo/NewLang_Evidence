#include <stdlib.h>
static unsigned changes;
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_fn_11(const size_t nl_local_4, const size_t nl_local_5);
static void nl_fn_10(void);

static size_t nl_fn_11(const size_t nl_local_4, const size_t nl_local_5)
{
    if (nl_local_4 != 49 || nl_local_5 != 7) abort();
    (void)nl_local_4;
    (void)nl_local_5;
    const _Bool nl_binary_4 = nl_local_4 == ((size_t)UINTMAX_C(49));
    size_t nl_if_value_1_5;
    if (nl_binary_4) {
        nl_if_value_1_5 = nl_local_5;
    } else {
        nl_if_value_1_5 = ((size_t)UINTMAX_C(1));
    }
    return nl_if_value_1_5;
}

static void nl_fn_10(void)
{
    size_t nl_local_1 = ((size_t)UINTMAX_C(49));
    (void)nl_local_1;
    const size_t nl_local_2 = ((size_t)UINTMAX_C(81));
    (void)nl_local_2;
    size_t nl_loan_result_8;
    {
        size_t *const nl_local_3 = &nl_local_1;
        (void)nl_local_3;
        const size_t nl_incoming_11 = ((size_t)UINTMAX_C(7));
        const size_t nl_replace_old_11 = *nl_local_3;
        if (++changes != 1 || nl_local_3 != &nl_local_1 ||
            nl_replace_old_11 != 49 || nl_incoming_11 != 7) abort();
        *nl_local_3 = nl_incoming_11;
        const size_t nl_actual_10_0 = nl_replace_old_11;
        const size_t nl_incoming_14 = ((size_t)UINTMAX_C(20));
        const size_t nl_replace_old_14 = *nl_local_3;
        if (++changes != 2 || nl_local_3 != &nl_local_1 ||
            nl_replace_old_14 != 7 || nl_incoming_14 != 20) abort();
        *nl_local_3 = nl_incoming_14;
        const size_t nl_actual_10_1 = nl_replace_old_14;
        const size_t nl_call_10 = nl_fn_11(nl_actual_10_0, nl_actual_10_1);
        nl_loan_result_8 = nl_call_10;
    }
    const size_t nl_local_6 = nl_loan_result_8;
    (void)nl_local_6;
    const size_t nl_local_7 = nl_local_1;
    (void)nl_local_7;
    const _Bool nl_binary_24 = nl_local_6 != ((size_t)UINTMAX_C(0));
    if (!(nl_binary_24)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const size_t nl_binary_29 = ((size_t)UINTMAX_C(49)) / nl_local_6;
    const size_t nl_local_8 = nl_binary_29;
    (void)nl_local_8;
    (void)nl_local_8;
    (void)nl_local_6;
    (void)nl_local_7;
    (void)nl_local_2;
    if (changes != 2 || nl_local_6 != 7 || nl_local_7 != 20 || nl_local_2 != 81 || nl_local_8 != 7) abort();
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
