#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
static uint8_t nl_fn_11(const uint8_t *const nl_local_6);
static void nl_fn_10(void);

static uint8_t nl_fn_11(const uint8_t *const nl_local_6)
{
    (void)nl_local_6;
    const uint8_t nl_read_3 = *nl_local_6;
    return nl_read_3;
}

static void nl_fn_10(void)
{
    const uint8_t nl_local_1 = 38;
    (void)nl_local_1;
    const uint8_t * nl_block_result_5;
    {
        const uint8_t nl_local_2 = 61;
        (void)nl_local_2;
        const uint8_t * nl_loan_result_9;
        {
            const uint8_t *const nl_local_3 = &nl_local_2;
            (void)nl_local_3;
            nl_loan_result_9 = nl_local_3;
        }
        nl_block_result_5 = nl_loan_result_9;
    }
    const uint8_t *const nl_local_4 = nl_block_result_5;
    (void)nl_local_4;
    uint8_t nl_loan_result_15;
    {
        const uint8_t *const nl_local_5 = &nl_local_1;
        (void)nl_local_5;
        const uint8_t *const nl_actual_17_0 = nl_local_5;
        const uint8_t nl_call_17 = nl_fn_11(nl_actual_17_0);
        nl_loan_result_15 = nl_call_17;
    }
    const uint8_t nl_local_7 = nl_loan_result_15;
    (void)nl_local_7;
    const uint8_t nl_int_23_0 = nl_local_7;
    const uint8_t nl_int_23_1 = 38;
    const _Bool nl_binary_23 = (_Bool)((uintmax_t)nl_int_23_0 == (uintmax_t)nl_int_23_1);
    if (!(nl_binary_23)) {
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
