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
    const uint8_t nl_local_3 = 33;
    (void)nl_local_3;
    uintptr_t nl_loan_result_11;
    {
        const uint8_t *const nl_local_4 = &nl_local_1;
        (void)nl_local_4;
        nl_loan_result_11 = (uintptr_t)nl_local_4;
    }
    uintptr_t nl_local_5 = nl_loan_result_11;
    (void)nl_local_5;
    uintptr_t nl_loan_result_17;
    {
        const uint8_t *const nl_local_6 = &nl_local_2;
        (void)nl_local_6;
        nl_loan_result_17 = (uintptr_t)nl_local_6;
    }
    const uintptr_t nl_local_7 = nl_loan_result_17;
    (void)nl_local_7;
    uintptr_t nl_loan_result_23;
    {
        const uint8_t *const nl_local_8 = &nl_local_3;
        (void)nl_local_8;
        nl_loan_result_23 = (uintptr_t)nl_local_8;
    }
    const uintptr_t nl_local_9 = nl_loan_result_23;
    (void)nl_local_9;
    const uintptr_t nl_local_10 = nl_local_5;
    (void)nl_local_10;
    uint8_t nl_loan_result_32;
    {
        const uint8_t *const nl_local_11 = (const uint8_t *)nl_local_5;
        (void)nl_local_11;
        const uint8_t nl_read_35 = *nl_local_11;
        nl_loan_result_32 = nl_read_35;
    }
    const uint8_t nl_local_12 = nl_loan_result_32;
    (void)nl_local_12;
    uintptr_t nl_loan_result_38;
    {
        uintptr_t *const nl_local_13 = &nl_local_5;
        (void)nl_local_13;
        const uintptr_t nl_incoming_40 = nl_local_7;
        const uintptr_t nl_replace_old_40 = *nl_local_13;
        *nl_local_13 = nl_incoming_40;
        nl_loan_result_38 = nl_replace_old_40;
    }
    const uintptr_t nl_local_14 = nl_loan_result_38;
    (void)nl_local_14;
    uintptr_t nl_loan_result_45;
    {
        uintptr_t *const nl_local_15 = &nl_local_5;
        (void)nl_local_15;
        const uintptr_t nl_read_48 = *nl_local_15;
        nl_loan_result_45 = nl_read_48;
    }
    const uintptr_t nl_local_16 = nl_loan_result_45;
    (void)nl_local_16;
    uint8_t nl_loan_result_51;
    {
        const uint8_t *const nl_local_17 = (const uint8_t *)nl_local_5;
        (void)nl_local_17;
        const uint8_t nl_read_54 = *nl_local_17;
        nl_loan_result_51 = nl_read_54;
    }
    const uint8_t nl_local_18 = nl_loan_result_51;
    (void)nl_local_18;
    {
        uintptr_t *const nl_local_19 = &nl_local_5;
        (void)nl_local_19;
        const uintptr_t nl_incoming_59 = nl_local_9;
        *nl_local_19 = nl_incoming_59;
    }
    uint8_t nl_loan_result_63;
    {
        const uint8_t *const nl_local_20 = (const uint8_t *)nl_local_5;
        (void)nl_local_20;
        const uint8_t nl_read_66 = *nl_local_20;
        nl_loan_result_63 = nl_read_66;
    }
    const uint8_t nl_local_21 = nl_loan_result_63;
    (void)nl_local_21;
    uint8_t nl_loan_result_69;
    {
        const uint8_t *const nl_local_22 = (const uint8_t *)nl_local_10;
        (void)nl_local_22;
        const uint8_t nl_read_72 = *nl_local_22;
        nl_loan_result_69 = nl_read_72;
    }
    const uint8_t nl_local_23 = nl_loan_result_69;
    (void)nl_local_23;
    uint8_t nl_loan_result_75;
    {
        const uint8_t *const nl_local_24 = (const uint8_t *)nl_local_14;
        (void)nl_local_24;
        const uint8_t nl_read_78 = *nl_local_24;
        nl_loan_result_75 = nl_read_78;
    }
    const uint8_t nl_local_25 = nl_loan_result_75;
    (void)nl_local_25;
    uint8_t nl_loan_result_81;
    {
        const uint8_t *const nl_local_26 = (const uint8_t *)nl_local_16;
        (void)nl_local_26;
        const uint8_t nl_read_84 = *nl_local_26;
        nl_loan_result_81 = nl_read_84;
    }
    const uint8_t nl_local_27 = nl_loan_result_81;
    (void)nl_local_27;
    const uint8_t nl_int_89_0 = nl_local_12;
    const uint8_t nl_int_89_1 = 11;
    const _Bool nl_binary_89 = (_Bool)((uintmax_t)nl_int_89_0 == (uintmax_t)nl_int_89_1);
    if (!(nl_binary_89)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_94_0 = nl_local_18;
    const uint8_t nl_int_94_1 = 22;
    const _Bool nl_binary_94 = (_Bool)((uintmax_t)nl_int_94_0 == (uintmax_t)nl_int_94_1);
    if (!(nl_binary_94)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_99_0 = nl_local_21;
    const uint8_t nl_int_99_1 = 33;
    const _Bool nl_binary_99 = (_Bool)((uintmax_t)nl_int_99_0 == (uintmax_t)nl_int_99_1);
    if (!(nl_binary_99)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_104_0 = nl_local_23;
    const uint8_t nl_int_104_1 = 11;
    const _Bool nl_binary_104 = (_Bool)((uintmax_t)nl_int_104_0 == (uintmax_t)nl_int_104_1);
    if (!(nl_binary_104)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_109_0 = nl_local_25;
    const uint8_t nl_int_109_1 = 11;
    const _Bool nl_binary_109 = (_Bool)((uintmax_t)nl_int_109_0 == (uintmax_t)nl_int_109_1);
    if (!(nl_binary_109)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_114_0 = nl_local_27;
    const uint8_t nl_int_114_1 = 22;
    const _Bool nl_binary_114 = (_Bool)((uintmax_t)nl_int_114_0 == (uintmax_t)nl_int_114_1);
    if (!(nl_binary_114)) {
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
