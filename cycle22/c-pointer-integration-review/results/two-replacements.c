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
    const uintptr_t nl_local_7 = nl_local_4;
    (void)nl_local_7;
    uintptr_t nl_loan_result_23;
    {
        uintptr_t *const nl_local_8 = &nl_local_4;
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
        const uint8_t *const nl_local_10 = (const uint8_t *)nl_local_4;
        (void)nl_local_10;
        const uint8_t nl_read_33 = *nl_local_10;
        nl_loan_result_30 = nl_read_33;
    }
    const uint8_t nl_local_11 = nl_loan_result_30;
    (void)nl_local_11;
    uintptr_t nl_loan_result_36;
    {
        uintptr_t *const nl_local_12 = &nl_local_4;
        (void)nl_local_12;
        const uintptr_t nl_incoming_38 = nl_local_7;
        const uintptr_t nl_replace_old_38 = *nl_local_12;
        *nl_local_12 = nl_incoming_38;
        nl_loan_result_36 = nl_replace_old_38;
    }
    const uintptr_t nl_local_13 = nl_loan_result_36;
    (void)nl_local_13;
    uint8_t nl_loan_result_43;
    {
        const uint8_t *const nl_local_14 = (const uint8_t *)nl_local_4;
        (void)nl_local_14;
        const uint8_t nl_read_46 = *nl_local_14;
        nl_loan_result_43 = nl_read_46;
    }
    const uint8_t nl_local_15 = nl_loan_result_43;
    (void)nl_local_15;
    uint8_t nl_loan_result_49;
    {
        const uint8_t *const nl_local_16 = (const uint8_t *)nl_local_9;
        (void)nl_local_16;
        const uint8_t nl_read_52 = *nl_local_16;
        nl_loan_result_49 = nl_read_52;
    }
    const uint8_t nl_local_17 = nl_loan_result_49;
    (void)nl_local_17;
    uint8_t nl_loan_result_55;
    {
        const uint8_t *const nl_local_18 = (const uint8_t *)nl_local_13;
        (void)nl_local_18;
        const uint8_t nl_read_58 = *nl_local_18;
        nl_loan_result_55 = nl_read_58;
    }
    const uint8_t nl_local_19 = nl_loan_result_55;
    (void)nl_local_19;
    uint8_t nl_loan_result_61;
    {
        const uint8_t *const nl_local_20 = (const uint8_t *)nl_local_6;
        (void)nl_local_20;
        const uint8_t nl_read_64 = *nl_local_20;
        nl_loan_result_61 = nl_read_64;
    }
    const uint8_t nl_local_21 = nl_loan_result_61;
    (void)nl_local_21;
    const uint8_t nl_int_69_0 = nl_local_11;
    const uint8_t nl_int_69_1 = 22;
    const _Bool nl_binary_69 = (_Bool)((uintmax_t)nl_int_69_0 == (uintmax_t)nl_int_69_1);
    if (!(nl_binary_69)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_74_0 = nl_local_15;
    const uint8_t nl_int_74_1 = 11;
    const _Bool nl_binary_74 = (_Bool)((uintmax_t)nl_int_74_0 == (uintmax_t)nl_int_74_1);
    if (!(nl_binary_74)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_79_0 = nl_local_17;
    const uint8_t nl_int_79_1 = 11;
    const _Bool nl_binary_79 = (_Bool)((uintmax_t)nl_int_79_0 == (uintmax_t)nl_int_79_1);
    if (!(nl_binary_79)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_84_0 = nl_local_19;
    const uint8_t nl_int_84_1 = 22;
    const _Bool nl_binary_84 = (_Bool)((uintmax_t)nl_int_84_0 == (uintmax_t)nl_int_84_1);
    if (!(nl_binary_84)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_89_0 = nl_local_21;
    const uint8_t nl_int_89_1 = 22;
    const _Bool nl_binary_89 = (_Bool)((uintmax_t)nl_int_89_0 == (uintmax_t)nl_int_89_1);
    if (!(nl_binary_89)) {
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
