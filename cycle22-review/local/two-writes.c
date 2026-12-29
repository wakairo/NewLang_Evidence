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
    const uint8_t nl_local_1 = 41;
    (void)nl_local_1;
    const uint8_t nl_local_2 = 199;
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
    uintptr_t nl_local_7 = nl_local_4;
    (void)nl_local_7;
    uintptr_t nl_loan_result_23;
    {
        uintptr_t *const nl_local_8 = &nl_local_7;
        (void)nl_local_8;
        const uintptr_t nl_incoming_25 = nl_local_6;
        const uintptr_t nl_replace_old_25 = *nl_local_8;
        *nl_local_8 = nl_incoming_25;
        nl_loan_result_23 = nl_replace_old_25;
    }
    const uintptr_t nl_local_9 = nl_loan_result_23;
    (void)nl_local_9;
    uint8_t nl_loan_result_30;
    {
        const uint8_t *const nl_local_10 = (const uint8_t *)nl_local_9;
        (void)nl_local_10;
        const uint8_t nl_read_33 = *nl_local_10;
        nl_loan_result_30 = nl_read_33;
    }
    const uint8_t nl_local_11 = nl_loan_result_30;
    (void)nl_local_11;
    uint8_t nl_loan_result_36;
    {
        const uint8_t *const nl_local_12 = (const uint8_t *)nl_local_7;
        (void)nl_local_12;
        const uint8_t nl_read_39 = *nl_local_12;
        nl_loan_result_36 = nl_read_39;
    }
    const uint8_t nl_local_13 = nl_loan_result_36;
    (void)nl_local_13;
    const uint8_t nl_int_44_0 = nl_local_11;
    const uint8_t nl_int_44_1 = 41;
    const _Bool nl_binary_44 = (_Bool)((uintmax_t)nl_int_44_0 == (uintmax_t)nl_int_44_1);
    if (!(nl_binary_44)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_49_0 = nl_local_13;
    const uint8_t nl_int_49_1 = 199;
    const _Bool nl_binary_49 = (_Bool)((uintmax_t)nl_int_49_0 == (uintmax_t)nl_int_49_1);
    if (!(nl_binary_49)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uintptr_t nl_loan_result_52;
    {
        uintptr_t *const nl_local_14 = &nl_local_7;
        (void)nl_local_14;
        const uintptr_t nl_incoming_54 = nl_local_4;
        const uintptr_t nl_replace_old_54 = *nl_local_14;
        *nl_local_14 = nl_incoming_54;
        nl_loan_result_52 = nl_replace_old_54;
    }
    const uintptr_t nl_local_15 = nl_loan_result_52;
    (void)nl_local_15;
    uint8_t nl_loan_result_59;
    {
        const uint8_t *const nl_local_16 = (const uint8_t *)nl_local_15;
        (void)nl_local_16;
        const uint8_t nl_read_62 = *nl_local_16;
        nl_loan_result_59 = nl_read_62;
    }
    const uint8_t nl_local_17 = nl_loan_result_59;
    (void)nl_local_17;
    uint8_t nl_loan_result_65;
    {
        const uint8_t *const nl_local_18 = (const uint8_t *)nl_local_7;
        (void)nl_local_18;
        const uint8_t nl_read_68 = *nl_local_18;
        nl_loan_result_65 = nl_read_68;
    }
    const uint8_t nl_local_19 = nl_loan_result_65;
    (void)nl_local_19;
    const uint8_t nl_int_73_0 = nl_local_17;
    const uint8_t nl_int_73_1 = 199;
    const _Bool nl_binary_73 = (_Bool)((uintmax_t)nl_int_73_0 == (uintmax_t)nl_int_73_1);
    if (!(nl_binary_73)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_78_0 = nl_local_19;
    const uint8_t nl_int_78_1 = 41;
    const _Bool nl_binary_78 = (_Bool)((uintmax_t)nl_int_78_0 == (uintmax_t)nl_int_78_1);
    if (!(nl_binary_78)) {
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
