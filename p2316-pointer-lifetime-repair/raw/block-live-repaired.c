#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
static uint8_t nl_fn_11(const uint8_t *const nl_local_10);
static void nl_fn_10(void);

static uint8_t nl_fn_11(const uint8_t *const nl_local_10)
{
    (void)nl_local_10;
    const uint8_t nl_read_3 = *nl_local_10;
    return nl_read_3;
}

static void nl_fn_10(void)
{
    uint8_t nl_local_1 = 38;
    (void)nl_local_1;
    const uint8_t nl_local_2 = 61;
    (void)nl_local_2;
    const uint8_t * nl_block_result_8;
    {
        const uint8_t * nl_loan_result_9;
        {
            const uint8_t *const nl_local_3 = &nl_local_1;
            (void)nl_local_3;
            nl_loan_result_9 = nl_local_3;
        }
        const uint8_t *const nl_local_4 = nl_loan_result_9;
        (void)nl_local_4;
        const uint8_t *const nl_local_5 = nl_local_4;
        (void)nl_local_5;
        nl_block_result_8 = nl_local_5;
    }
    const uint8_t *const nl_local_6 = nl_block_result_8;
    (void)nl_local_6;
    uint8_t nl_loan_result_21;
    {
        uint8_t *const nl_local_7 = &nl_local_1;
        (void)nl_local_7;
        const uint8_t nl_incoming_23 = 91;
        const uint8_t nl_replace_old_23 = *nl_local_7;
        *nl_local_7 = nl_incoming_23;
        nl_loan_result_21 = nl_replace_old_23;
    }
    const uint8_t nl_local_8 = nl_loan_result_21;
    (void)nl_local_8;
    uint8_t nl_loan_result_28;
    {
        const uint8_t *const nl_local_9 = nl_local_6;
        (void)nl_local_9;
        const uint8_t *const nl_actual_30_0 = nl_local_9;
        const uint8_t nl_call_30 = nl_fn_11(nl_actual_30_0);
        nl_loan_result_28 = nl_call_30;
    }
    const uint8_t nl_local_11 = nl_loan_result_28;
    (void)nl_local_11;
    const uint8_t nl_int_36_0 = nl_local_8;
    const uint8_t nl_int_36_1 = 38;
    const _Bool nl_binary_36 = (_Bool)((uintmax_t)nl_int_36_0 == (uintmax_t)nl_int_36_1);
    if (!(nl_binary_36)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_41_0 = nl_local_11;
    const uint8_t nl_int_41_1 = 91;
    const _Bool nl_binary_41 = (_Bool)((uintmax_t)nl_int_41_0 == (uintmax_t)nl_int_41_1);
    if (!(nl_binary_41)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_46_0 = nl_local_1;
    const uint8_t nl_int_46_1 = 91;
    const _Bool nl_binary_46 = (_Bool)((uintmax_t)nl_int_46_0 == (uintmax_t)nl_int_46_1);
    if (!(nl_binary_46)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_51_0 = nl_local_2;
    const uint8_t nl_int_51_1 = 61;
    const _Bool nl_binary_51 = (_Bool)((uintmax_t)nl_int_51_0 == (uintmax_t)nl_int_51_1);
    if (!(nl_binary_51)) {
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
