#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
typedef struct { uint8_t f0; uint8_t f1; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 1, "NewLang nominal field layout");
static uint8_t nl_fn_11(uint8_t *const nl_local_4, const _Bool nl_local_5, const uint8_t nl_local_6);
static void nl_fn_10(void);

static uint8_t nl_fn_11(uint8_t *const nl_local_4, const _Bool nl_local_5, const uint8_t nl_local_6)
{
    (void)nl_local_4;
    (void)nl_local_5;
    (void)nl_local_6;
    if (nl_local_5) {
        const uint8_t nl_incoming_2 = nl_local_6;
        const uint8_t nl_replace_old_2 = *nl_local_4;
        *nl_local_4 = nl_incoming_2;
        return nl_replace_old_2;
    } else {
        const uint8_t nl_read_3 = *nl_local_4;
        return nl_read_3;
    }
}

static void nl_fn_10(void)
{
    const uint8_t nl_member_4 = 29;
    const uint8_t nl_member_6 = 83;
    const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const uint8_t nl_member_11 = 31;
    const uint8_t nl_member_13 = 97;
    const nl_type_10 nl_product_9 = { .f0 = nl_member_11, .f1 = nl_member_13, };
    nl_type_10 nl_local_2 = nl_product_9;
    (void)nl_local_2;
    uint8_t nl_loan_result_16;
    {
        uint8_t *const nl_local_3 = &nl_local_1.f0;
        (void)nl_local_3;
        uint8_t *const nl_actual_18_0 = nl_local_3;
        const _Bool nl_actual_18_1 = ((_Bool)1);
        const uint8_t nl_actual_18_2 = 53;
        const uint8_t nl_call_18 = nl_fn_11(nl_actual_18_0, nl_actual_18_1, nl_actual_18_2);
        nl_loan_result_16 = nl_call_18;
    }
    const uint8_t nl_local_7 = nl_loan_result_16;
    (void)nl_local_7;
    uint8_t nl_loan_result_24;
    {
        uint8_t *const nl_local_8 = &nl_local_2.f0;
        (void)nl_local_8;
        uint8_t *const nl_actual_26_0 = nl_local_8;
        const _Bool nl_actual_26_1 = ((_Bool)0);
        const uint8_t nl_actual_26_2 = 53;
        const uint8_t nl_call_26 = nl_fn_11(nl_actual_26_0, nl_actual_26_1, nl_actual_26_2);
        nl_loan_result_24 = nl_call_26;
    }
    const uint8_t nl_local_12 = nl_loan_result_24;
    (void)nl_local_12;
    const uint8_t nl_int_34_0 = nl_local_7;
    const uint8_t nl_int_34_1 = 29;
    const _Bool nl_binary_34 = (_Bool)((uintmax_t)nl_int_34_0 == (uintmax_t)nl_int_34_1);
    if (!(nl_binary_34)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_39_0 = nl_local_1.f0;
    const uint8_t nl_int_39_1 = 53;
    const _Bool nl_binary_39 = (_Bool)((uintmax_t)nl_int_39_0 == (uintmax_t)nl_int_39_1);
    if (!(nl_binary_39)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_44_0 = nl_local_12;
    const uint8_t nl_int_44_1 = 31;
    const _Bool nl_binary_44 = (_Bool)((uintmax_t)nl_int_44_0 == (uintmax_t)nl_int_44_1);
    if (!(nl_binary_44)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_49_0 = nl_local_2.f0;
    const uint8_t nl_int_49_1 = 31;
    const _Bool nl_binary_49 = (_Bool)((uintmax_t)nl_int_49_0 == (uintmax_t)nl_int_49_1);
    if (!(nl_binary_49)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_54_0 = nl_local_1.f1;
    const uint8_t nl_int_54_1 = 83;
    const _Bool nl_binary_54 = (_Bool)((uintmax_t)nl_int_54_0 == (uintmax_t)nl_int_54_1);
    if (!(nl_binary_54)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_59_0 = nl_local_2.f1;
    const uint8_t nl_int_59_1 = 97;
    const _Bool nl_binary_59 = (_Bool)((uintmax_t)nl_int_59_0 == (uintmax_t)nl_int_59_1);
    if (!(nl_binary_59)) {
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
