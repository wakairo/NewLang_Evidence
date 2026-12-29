#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
static uint8_t nl_fn_10(const _Bool nl_local_1);
static void nl_fn_11(void);

static uint8_t nl_fn_10(const _Bool nl_local_1)
{
    (void)nl_local_1;
    const uint8_t nl_local_2 = 31;
    (void)nl_local_2;
    const uint8_t nl_local_3 = 59;
    (void)nl_local_3;
    uintptr_t nl_loan_result_8;
    {
        const uint8_t *const nl_local_4 = &nl_local_2;
        (void)nl_local_4;
        nl_loan_result_8 = (uintptr_t)nl_local_4;
    }
    const uintptr_t nl_local_5 = nl_loan_result_8;
    (void)nl_local_5;
    uintptr_t nl_loan_result_14;
    {
        const uint8_t *const nl_local_6 = &nl_local_3;
        (void)nl_local_6;
        nl_loan_result_14 = (uintptr_t)nl_local_6;
    }
    const uintptr_t nl_local_7 = nl_loan_result_14;
    (void)nl_local_7;
    uint8_t nl_if_value_1_21;
    if (nl_local_1) {
        uintptr_t nl_local_8 = nl_local_5;
        (void)nl_local_8;
        {
            uintptr_t *const nl_local_9 = &nl_local_8;
            (void)nl_local_9;
            const uintptr_t nl_incoming_7 = nl_local_7;
            *nl_local_9 = nl_incoming_7;
        }
        uint8_t nl_loan_result_11;
        {
            const uint8_t *const nl_local_10 = (const uint8_t *)nl_local_8;
            (void)nl_local_10;
            const uint8_t nl_read_14 = *nl_local_10;
            nl_loan_result_11 = nl_read_14;
        }
        nl_if_value_1_21 = nl_loan_result_11;
    } else {
        uint8_t nl_loan_result_2;
        {
            const uint8_t *const nl_local_8 = (const uint8_t *)nl_local_5;
            (void)nl_local_8;
            const uint8_t nl_read_5 = *nl_local_8;
            nl_loan_result_2 = nl_read_5;
        }
        nl_if_value_1_21 = nl_loan_result_2;
    }
    return nl_if_value_1_21;
}

static void nl_fn_11(void)
{
    const _Bool nl_actual_2_0 = ((_Bool)1);
    const uint8_t nl_call_2 = nl_fn_10(nl_actual_2_0);
    const uint8_t nl_local_8 = nl_call_2;
    (void)nl_local_8;
    const _Bool nl_actual_6_0 = ((_Bool)0);
    const uint8_t nl_call_6 = nl_fn_10(nl_actual_6_0);
    const uint8_t nl_local_16 = nl_call_6;
    (void)nl_local_16;
    const uint8_t nl_int_12_0 = nl_local_8;
    const uint8_t nl_int_12_1 = 59;
    const _Bool nl_binary_12 = (_Bool)((uintmax_t)nl_int_12_0 == (uintmax_t)nl_int_12_1);
    if (!(nl_binary_12)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_17_0 = nl_local_16;
    const uint8_t nl_int_17_1 = 31;
    const _Bool nl_binary_17 = (_Bool)((uintmax_t)nl_int_17_0 == (uintmax_t)nl_int_17_1);
    if (!(nl_binary_17)) {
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
