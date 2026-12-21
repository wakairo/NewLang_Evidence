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
static uint8_t nl_fn_11(const nl_type_10 *const nl_local_3);
static uint8_t nl_fn_12(nl_type_10 *const nl_local_6, const uint8_t nl_local_7);
static void nl_fn_10(void);

static uint8_t nl_fn_11(const nl_type_10 *const nl_local_3)
{
    (void)nl_local_3;
    const uint8_t *const nl_field_ref_3 = &(nl_local_3->f0);
    const uint8_t nl_read_4 = *nl_field_ref_3;
    return nl_read_4;
}

static uint8_t nl_fn_12(nl_type_10 *const nl_local_6, const uint8_t nl_local_7)
{
    (void)nl_local_6;
    (void)nl_local_7;
    uint8_t *const nl_field_ref_4 = &(nl_local_6->f0);
    const uint8_t nl_incoming_2 = nl_local_7;
    const uint8_t nl_replace_old_2 = *nl_field_ref_4;
    *nl_field_ref_4 = nl_incoming_2;
    return nl_replace_old_2;
}

static void nl_fn_10(void)
{
    const uint8_t nl_member_4 = 23;
    const uint8_t nl_member_6 = 71;
    const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    uint8_t nl_loan_result_9;
    {
        const nl_type_10 *const nl_local_2 = &nl_local_1;
        (void)nl_local_2;
        const nl_type_10 *const nl_actual_11_0 = nl_local_2;
        const uint8_t nl_call_11 = nl_fn_11(nl_actual_11_0);
        nl_loan_result_9 = nl_call_11;
    }
    const uint8_t nl_local_4 = nl_loan_result_9;
    (void)nl_local_4;
    uint8_t nl_loan_result_15;
    {
        nl_type_10 *const nl_local_5 = &nl_local_1;
        (void)nl_local_5;
        nl_type_10 *const nl_actual_17_0 = nl_local_5;
        const uint8_t nl_actual_17_1 = 41;
        const uint8_t nl_call_17 = nl_fn_12(nl_actual_17_0, nl_actual_17_1);
        nl_loan_result_15 = nl_call_17;
    }
    const uint8_t nl_local_8 = nl_loan_result_15;
    (void)nl_local_8;
    uint8_t nl_loan_result_22;
    {
        const nl_type_10 *const nl_local_9 = &nl_local_1;
        (void)nl_local_9;
        const nl_type_10 *const nl_actual_24_0 = nl_local_9;
        const uint8_t nl_call_24 = nl_fn_11(nl_actual_24_0);
        nl_loan_result_22 = nl_call_24;
    }
    const uint8_t nl_local_11 = nl_loan_result_22;
    (void)nl_local_11;
    const uint8_t nl_int_30_0 = nl_local_4;
    const uint8_t nl_int_30_1 = 23;
    const _Bool nl_binary_30 = (_Bool)((uintmax_t)nl_int_30_0 == (uintmax_t)nl_int_30_1);
    if (!(nl_binary_30)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_35_0 = nl_local_8;
    const uint8_t nl_int_35_1 = 23;
    const _Bool nl_binary_35 = (_Bool)((uintmax_t)nl_int_35_0 == (uintmax_t)nl_int_35_1);
    if (!(nl_binary_35)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_40_0 = nl_local_11;
    const uint8_t nl_int_40_1 = 41;
    const _Bool nl_binary_40 = (_Bool)((uintmax_t)nl_int_40_0 == (uintmax_t)nl_int_40_1);
    if (!(nl_binary_40)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_45_0 = nl_local_1.f1;
    const uint8_t nl_int_45_1 = 71;
    const _Bool nl_binary_45 = (_Bool)((uintmax_t)nl_int_45_0 == (uintmax_t)nl_int_45_1);
    if (!(nl_binary_45)) {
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
