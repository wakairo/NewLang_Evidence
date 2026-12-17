#include <stdlib.h>
static unsigned changes;
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static void nl_fn_10(void);

static void nl_fn_10(void)
{
    size_t nl_local_1 = ((size_t)UINTMAX_C(33));
    (void)nl_local_1;
    size_t nl_loan_result_5;
    {
        size_t *const nl_local_2 = &nl_local_1;
        (void)nl_local_2;
        size_t *const nl_local_3 = nl_local_2;
        (void)nl_local_3;
        const size_t nl_incoming_10 = ((size_t)UINTMAX_C(9));
        const size_t nl_replace_old_10 = *nl_local_3;
        if (++changes != 1 || nl_local_3 != &nl_local_1 ||
            nl_replace_old_10 != 33 || nl_incoming_10 != 9) abort();
        *nl_local_3 = nl_incoming_10;
        const size_t nl_local_4 = nl_replace_old_10;
        (void)nl_local_4;
        nl_loan_result_5 = nl_local_4;
    }
    const size_t nl_local_5 = nl_loan_result_5;
    (void)nl_local_5;
    const size_t nl_local_6 = nl_local_1;
    (void)nl_local_6;
    (void)nl_local_5;
    (void)nl_local_6;
    if (changes != 1 || nl_local_5 != 33 || nl_local_6 != 9) abort();
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
