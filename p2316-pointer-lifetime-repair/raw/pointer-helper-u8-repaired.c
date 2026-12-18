#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
static uint8_t nl_fn_11(const uint8_t *const nl_local_9);
static void nl_fn_10(void);

static uint8_t nl_fn_11(const uint8_t *const nl_local_9)
{
    (void)nl_local_9;
    const uint8_t *const nl_local_10 = nl_local_9;
    (void)nl_local_10;
    const uint8_t nl_read_6 = *nl_local_10;
    return nl_read_6;
}

static void nl_fn_10(void)
{
    uint8_t nl_local_1 = 38;
    (void)nl_local_1;
    const uint8_t nl_local_2 = 61;
    (void)nl_local_2;
    const uint8_t * nl_loan_result_8;
    {
        const uint8_t *const nl_local_3 = &nl_local_1;
        (void)nl_local_3;
        nl_loan_result_8 = nl_local_3;
    }
    const uint8_t *const nl_local_4 = nl_loan_result_8;
    (void)nl_local_4;
    const uint8_t *const nl_local_5 = nl_local_4;
    (void)nl_local_5;
    uint8_t nl_loan_result_17;
    {
        uint8_t *const nl_local_6 = &nl_local_1;
        (void)nl_local_6;
        const uint8_t nl_incoming_19 = 91;
        const uint8_t nl_replace_old_19 = *nl_local_6;
        *nl_local_6 = nl_incoming_19;
        nl_loan_result_17 = nl_replace_old_19;
    }
    const uint8_t nl_local_7 = nl_loan_result_17;
    (void)nl_local_7;
    uint8_t nl_loan_result_24;
    {
        const uint8_t *const nl_local_8 = nl_local_5;
        (void)nl_local_8;
        const uint8_t *const nl_actual_26_0 = nl_local_8;
        const uint8_t nl_call_26 = nl_fn_11(nl_actual_26_0);
        nl_loan_result_24 = nl_call_26;
    }
    const uint8_t nl_local_11 = nl_loan_result_24;
    (void)nl_local_11;
    const uint8_t nl_int_32_0 = nl_local_7;
    const uint8_t nl_int_32_1 = 38;
    const _Bool nl_binary_32 = (_Bool)((uintmax_t)nl_int_32_0 == (uintmax_t)nl_int_32_1);
    if (!(nl_binary_32)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_37_0 = nl_local_11;
    const uint8_t nl_int_37_1 = 91;
    const _Bool nl_binary_37 = (_Bool)((uintmax_t)nl_int_37_0 == (uintmax_t)nl_int_37_1);
    if (!(nl_binary_37)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_42_0 = nl_local_1;
    const uint8_t nl_int_42_1 = 91;
    const _Bool nl_binary_42 = (_Bool)((uintmax_t)nl_int_42_0 == (uintmax_t)nl_int_42_1);
    if (!(nl_binary_42)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_47_0 = nl_local_2;
    const uint8_t nl_int_47_1 = 61;
    const _Bool nl_binary_47 = (_Bool)((uintmax_t)nl_int_47_0 == (uintmax_t)nl_int_47_1);
    if (!(nl_binary_47)) {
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
