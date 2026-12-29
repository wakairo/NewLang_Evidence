#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    const uint8_t nl_local_1 = 11;
    (void)nl_local_1;
    const uint8_t nl_local_2 = 22;
    (void)nl_local_2;
    uintptr_t nl_loan_result_8;
    {
        const uint8_t *const nl_local_3 = &nl_local_1;
        (void)nl_local_3;
        nl_loan_result_8 = (uintptr_t)nl_local_3;
    }
    uintptr_t nl_local_4 = nl_loan_result_8;
    (void)nl_local_4;
    uintptr_t nl_loan_result_14;
    {
        const uint8_t *const nl_local_5 = &nl_local_2;
        (void)nl_local_5;
        nl_loan_result_14 = (uintptr_t)nl_local_5;
    }
    const uintptr_t nl_local_6 = nl_loan_result_14;
    (void)nl_local_6;
    uintptr_t nl_loan_result_20;
    {
        uintptr_t *const nl_local_7 = &nl_local_4;
        (void)nl_local_7;
        const uintptr_t nl_incoming_22 = nl_local_6;
        const uintptr_t nl_replace_old_22 = *nl_local_7;
        *nl_local_7 = nl_incoming_22;
        nl_loan_result_20 = nl_replace_old_22;
    }
    const uintptr_t nl_local_8 = nl_loan_result_20;
    (void)nl_local_8;
    uint8_t nl_loan_result_27;
    {
        const uint8_t *const nl_local_9 = (const uint8_t *)nl_local_8;
        (void)nl_local_9;
        const uint8_t nl_read_30 = *nl_local_9;
        nl_loan_result_27 = nl_read_30;
    }
    const uint8_t nl_local_10 = nl_loan_result_27;
    (void)nl_local_10;
    uint8_t nl_loan_result_33;
    {
        const uint8_t *const nl_local_11 = (const uint8_t *)nl_local_4;
        (void)nl_local_11;
        const uint8_t nl_read_36 = *nl_local_11;
        nl_loan_result_33 = nl_read_36;
    }
    const uint8_t nl_local_12 = nl_loan_result_33;
    (void)nl_local_12;
    const uint8_t nl_int_41_0 = nl_local_10;
    const uint8_t nl_int_41_1 = 11;
    const _Bool nl_binary_41 = (_Bool)((uintmax_t)nl_int_41_0 == (uintmax_t)nl_int_41_1);
    if (!(nl_binary_41)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_46_0 = nl_local_12;
    const uint8_t nl_int_46_1 = 22;
    const _Bool nl_binary_46 = (_Bool)((uintmax_t)nl_int_46_0 == (uintmax_t)nl_int_46_1);
    if (!(nl_binary_46)) {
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
