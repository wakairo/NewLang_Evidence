#include <stdlib.h>
#define main archived_entry
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static uint8_t nl_fn_10(const size_t nl_local_1);
static void nl_fn_11(void);

static uint8_t nl_fn_10(const size_t nl_local_1)
{
    (void)nl_local_1;
    uint8_t nl_local_2 = 19;
    (void)nl_local_2;
    uint8_t nl_loan_result_5;
    {
        uint8_t *const nl_local_3 = &nl_local_2;
        (void)nl_local_3;
        const uint8_t nl_incoming_7 = 88;
        const uint8_t nl_replace_old_7 = *nl_local_3;
        *nl_local_3 = nl_incoming_7;
        if (nl_local_3 != &nl_local_2 || nl_replace_old_7 != 19) abort();
        nl_loan_result_5 = nl_replace_old_7;
    }
    const uint8_t nl_local_4 = nl_loan_result_5;
    (void)nl_local_4;
    if (nl_local_2 != 88 || nl_local_4 != 19) abort();
    const _Bool nl_binary_14 = nl_local_1 == ((size_t)UINTMAX_C(257));
    uint8_t nl_if_value_1_15;
    if (nl_binary_14) {
        nl_if_value_1_15 = 134;
    } else {
        nl_if_value_1_15 = 211;
    }
    const uint8_t nl_local_5 = nl_if_value_1_15;
    (void)nl_local_5;
    return nl_local_5;
}

static void nl_fn_11(void)
{
    const size_t nl_actual_2_0 = ((size_t)UINTMAX_C(257));
    const uint8_t nl_call_2 = nl_fn_10(nl_actual_2_0);
    const uint8_t nl_local_6 = nl_call_2;
    (void)nl_local_6;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}

#undef main
int main(void) {
    return archived_entry() || nl_fn_10(257) != 134 || nl_fn_10(258) != 211;
}
