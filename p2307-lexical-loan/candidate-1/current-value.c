#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static void nl_fn_10(void);

static void nl_fn_10(void)
{
    const size_t nl_local_1 = ((size_t)UINTMAX_C(7));
    (void)nl_local_1;
    uint8_t nl_local_2 = (uint8_t)nl_local_1;
    (void)nl_local_2;
    uint8_t nl_loan_result_9;
    {
        uint8_t *const nl_local_3 = &nl_local_2;
        (void)nl_local_3;
        const uint8_t nl_incoming_11 = 9;
        const uint8_t nl_replace_old_11 = *nl_local_3;
        *nl_local_3 = nl_incoming_11;
        nl_loan_result_9 = nl_replace_old_11;
    }
    const uint8_t nl_local_4 = nl_loan_result_9;
    (void)nl_local_4;
    const size_t nl_local_5 = (size_t)nl_local_2;
    (void)nl_local_5;
    const size_t nl_local_6 = ((size_t)UINTMAX_C(9));
    (void)nl_local_6;
    const _Bool nl_binary_25 = nl_local_5 == nl_local_6;
    const _Bool nl_local_7 = nl_binary_25;
    (void)nl_local_7;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
