#include <stdlib.h>
static unsigned changes;
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    uint8_t nl_local_1 = 33;
    (void)nl_local_1;
    uint8_t nl_loan_result_5;
    {
        uint8_t *const nl_local_2 = &nl_local_1;
        (void)nl_local_2;
        const uint8_t nl_incoming_7 = 9;
        const uint8_t nl_replace_old_7 = *nl_local_2;
        if (++changes != 1 || nl_local_2 != &nl_local_1 ||
            nl_replace_old_7 != 33 || nl_incoming_7 != 9) abort();
        *nl_local_2 = nl_incoming_7;
        const uint8_t nl_local_3 = nl_replace_old_7;
        (void)nl_local_3;
        nl_loan_result_5 = nl_local_3;
    }
    const uint8_t nl_local_4 = nl_loan_result_5;
    (void)nl_local_4;
    const uint8_t nl_local_5 = nl_local_1;
    (void)nl_local_5;
    (void)nl_local_4;
    (void)nl_local_5;
    if (changes != 1 || nl_local_4 != 33 || nl_local_5 != 9) abort();
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
