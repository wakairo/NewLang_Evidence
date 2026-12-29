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
    const uintptr_t nl_local_4 = nl_loan_result_8;
    (void)nl_local_4;
    uintptr_t nl_loan_result_14;
    {
        const uint8_t *const nl_local_5 = &nl_local_2;
        (void)nl_local_5;
        nl_loan_result_14 = (uintptr_t)nl_local_5;
    }
    const uintptr_t nl_local_6 = nl_loan_result_14;
    (void)nl_local_6;
    const uintptr_t nl_local_7 = nl_local_4;
    (void)nl_local_7;
    const uintptr_t nl_local_8 = nl_local_4;
    (void)nl_local_8;
    uint8_t nl_loan_result_26;
    {
        const uint8_t *const nl_local_9 = (const uint8_t *)nl_local_6;
        (void)nl_local_9;
        const uint8_t nl_read_29 = *nl_local_9;
        nl_loan_result_26 = nl_read_29;
    }
    const uint8_t nl_local_10 = nl_loan_result_26;
    (void)nl_local_10;
    const uintptr_t nl_local_11 = nl_local_6;
    (void)nl_local_11;
    uint8_t nl_loan_result_35;
    {
        const uint8_t *const nl_local_12 = (const uint8_t *)nl_local_4;
        (void)nl_local_12;
        const uint8_t nl_read_38 = *nl_local_12;
        nl_loan_result_35 = nl_read_38;
    }
    const uint8_t nl_local_13 = nl_loan_result_35;
    (void)nl_local_13;
    uint8_t nl_loan_result_41;
    {
        const uint8_t *const nl_local_14 = (const uint8_t *)nl_local_8;
        (void)nl_local_14;
        const uint8_t nl_read_44 = *nl_local_14;
        nl_loan_result_41 = nl_read_44;
    }
    const uint8_t nl_local_15 = nl_loan_result_41;
    (void)nl_local_15;
    uint8_t nl_loan_result_47;
    {
        const uint8_t *const nl_local_16 = (const uint8_t *)nl_local_11;
        (void)nl_local_16;
        const uint8_t nl_read_50 = *nl_local_16;
        nl_loan_result_47 = nl_read_50;
    }
    const uint8_t nl_local_17 = nl_loan_result_47;
    (void)nl_local_17;
    uint8_t nl_loan_result_53;
    {
        const uint8_t *const nl_local_18 = (const uint8_t *)nl_local_6;
        (void)nl_local_18;
        const uint8_t nl_read_56 = *nl_local_18;
        nl_loan_result_53 = nl_read_56;
    }
    const uint8_t nl_local_19 = nl_loan_result_53;
    (void)nl_local_19;
    const uint8_t nl_int_61_0 = nl_local_10;
    const uint8_t nl_int_61_1 = 22;
    const _Bool nl_binary_61 = (_Bool)((uintmax_t)nl_int_61_0 == (uintmax_t)nl_int_61_1);
    if (!(nl_binary_61)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_66_0 = nl_local_13;
    const uint8_t nl_int_66_1 = 11;
    const _Bool nl_binary_66 = (_Bool)((uintmax_t)nl_int_66_0 == (uintmax_t)nl_int_66_1);
    if (!(nl_binary_66)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_71_0 = nl_local_15;
    const uint8_t nl_int_71_1 = 11;
    const _Bool nl_binary_71 = (_Bool)((uintmax_t)nl_int_71_0 == (uintmax_t)nl_int_71_1);
    if (!(nl_binary_71)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_76_0 = nl_local_17;
    const uint8_t nl_int_76_1 = 22;
    const _Bool nl_binary_76 = (_Bool)((uintmax_t)nl_int_76_0 == (uintmax_t)nl_int_76_1);
    if (!(nl_binary_76)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_81_0 = nl_local_19;
    const uint8_t nl_int_81_1 = 22;
    const _Bool nl_binary_81 = (_Bool)((uintmax_t)nl_int_81_0 == (uintmax_t)nl_int_81_1);
    if (!(nl_binary_81)) {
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
