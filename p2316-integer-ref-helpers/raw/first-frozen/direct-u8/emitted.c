#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    uint8_t nl_local_1 = 38;
    (void)nl_local_1;
    const uint8_t nl_local_2 = 61;
    (void)nl_local_2;
    uint8_t nl_loan_result_8;
    {
        const uint8_t *const nl_local_3 = &nl_local_1;
        (void)nl_local_3;
        const uint8_t nl_read_11 = *nl_local_3;
        nl_loan_result_8 = nl_read_11;
    }
    const uint8_t nl_local_4 = nl_loan_result_8;
    (void)nl_local_4;
    uint8_t nl_loan_result_14;
    {
        uint8_t *const nl_local_5 = &nl_local_1;
        (void)nl_local_5;
        uint8_t *const nl_local_6 = nl_local_5;
        (void)nl_local_6;
        const uint8_t nl_incoming_19 = 47;
        *nl_local_5 = nl_incoming_19;
        const uint8_t nl_incoming_23 = 91;
        const uint8_t nl_replace_old_23 = *nl_local_6;
        *nl_local_6 = nl_incoming_23;
        nl_loan_result_14 = nl_replace_old_23;
    }
    const uint8_t nl_local_7 = nl_loan_result_14;
    (void)nl_local_7;
    uint8_t nl_loan_result_28;
    {
        const uint8_t *const nl_local_8 = &nl_local_1;
        (void)nl_local_8;
        const uint8_t nl_read_31 = *nl_local_8;
        nl_loan_result_28 = nl_read_31;
    }
    const uint8_t nl_local_9 = nl_loan_result_28;
    (void)nl_local_9;
    const uint8_t nl_int_36_0 = nl_local_4;
    const uint8_t nl_int_36_1 = 38;
    const _Bool nl_binary_36 = (_Bool)((uintmax_t)nl_int_36_0 == (uintmax_t)nl_int_36_1);
    if (!(nl_binary_36)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_41_0 = nl_local_7;
    const uint8_t nl_int_41_1 = 47;
    const _Bool nl_binary_41 = (_Bool)((uintmax_t)nl_int_41_0 == (uintmax_t)nl_int_41_1);
    if (!(nl_binary_41)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_46_0 = nl_local_9;
    const uint8_t nl_int_46_1 = 91;
    const _Bool nl_binary_46 = (_Bool)((uintmax_t)nl_int_46_0 == (uintmax_t)nl_int_46_1);
    if (!(nl_binary_46)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_51_0 = nl_local_1;
    const uint8_t nl_int_51_1 = 91;
    const _Bool nl_binary_51 = (_Bool)((uintmax_t)nl_int_51_0 == (uintmax_t)nl_int_51_1);
    if (!(nl_binary_51)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_56_0 = nl_local_2;
    const uint8_t nl_int_56_1 = 61;
    const _Bool nl_binary_56 = (_Bool)((uintmax_t)nl_int_56_0 == (uintmax_t)nl_int_56_1);
    if (!(nl_binary_56)) {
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
