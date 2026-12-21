#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
typedef struct { uint8_t f0; uint8_t f1; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 2 && _Alignof(nl_type_11) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 1, "NewLang nominal field layout");
typedef struct { uint8_t tag; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 1 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
static uint8_t nl_fn_11(uint8_t *const nl_local_3, const _Bool nl_local_4, const nl_type_10 nl_local_5);
static void nl_fn_10(void);

static uint8_t nl_fn_11(uint8_t *const nl_local_3, const _Bool nl_local_4, const nl_type_10 nl_local_5)
{
    (void)nl_local_3;
    (void)nl_local_4;
    (void)nl_local_5;
    if (nl_local_4) {
        return 61;
    } else {
        const nl_type_10 nl_matched_2_3 = nl_local_5;
        switch (nl_matched_2_3.tag) {
        case 1: {
            return 73;
        }
        case 2: {
            break;
        }
        default: abort();
        }
    }
    const uint8_t nl_incoming_12 = 99;
    const uint8_t nl_replace_old_12 = *nl_local_3;
    *nl_local_3 = nl_incoming_12;
    return nl_replace_old_12;
}

static void nl_fn_10(void)
{
    const uint8_t nl_member_4 = 23;
    const uint8_t nl_member_6 = 27;
    const nl_type_11 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    nl_type_11 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    uint8_t nl_loan_result_9;
    {
        uint8_t *const nl_local_2 = &nl_local_1.f0;
        (void)nl_local_2;
        uint8_t *const nl_actual_11_0 = nl_local_2;
        const _Bool nl_actual_11_1 = ((_Bool)1);
        nl_type_10 nl_result_14 = {.tag = 2};
        const nl_type_10 nl_actual_11_2 = nl_result_14;
        const uint8_t nl_call_11 = nl_fn_11(nl_actual_11_0, nl_actual_11_1, nl_actual_11_2);
        nl_loan_result_9 = nl_call_11;
    }
    const uint8_t nl_local_6 = nl_loan_result_9;
    (void)nl_local_6;
    const uint8_t nl_int_19_0 = nl_local_6;
    const uint8_t nl_int_19_1 = 61;
    const _Bool nl_binary_19 = (_Bool)((uintmax_t)nl_int_19_0 == (uintmax_t)nl_int_19_1);
    if (!(nl_binary_19)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_24_0 = nl_local_1.f0;
    const uint8_t nl_int_24_1 = 23;
    const _Bool nl_binary_24 = (_Bool)((uintmax_t)nl_int_24_0 == (uintmax_t)nl_int_24_1);
    if (!(nl_binary_24)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint8_t nl_loan_result_27;
    {
        uint8_t *const nl_local_7 = &nl_local_1.f0;
        (void)nl_local_7;
        uint8_t *const nl_actual_29_0 = nl_local_7;
        const _Bool nl_actual_29_1 = ((_Bool)0);
        nl_type_10 nl_result_32 = {.tag = 1};
        const nl_type_10 nl_actual_29_2 = nl_result_32;
        const uint8_t nl_call_29 = nl_fn_11(nl_actual_29_0, nl_actual_29_1, nl_actual_29_2);
        nl_loan_result_27 = nl_call_29;
    }
    const uint8_t nl_local_11 = nl_loan_result_27;
    (void)nl_local_11;
    const uint8_t nl_int_37_0 = nl_local_11;
    const uint8_t nl_int_37_1 = 73;
    const _Bool nl_binary_37 = (_Bool)((uintmax_t)nl_int_37_0 == (uintmax_t)nl_int_37_1);
    if (!(nl_binary_37)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_42_0 = nl_local_1.f0;
    const uint8_t nl_int_42_1 = 23;
    const _Bool nl_binary_42 = (_Bool)((uintmax_t)nl_int_42_0 == (uintmax_t)nl_int_42_1);
    if (!(nl_binary_42)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint8_t nl_loan_result_45;
    {
        uint8_t *const nl_local_12 = &nl_local_1.f0;
        (void)nl_local_12;
        uint8_t *const nl_actual_47_0 = nl_local_12;
        const _Bool nl_actual_47_1 = ((_Bool)0);
        nl_type_10 nl_result_50 = {.tag = 2};
        const nl_type_10 nl_actual_47_2 = nl_result_50;
        const uint8_t nl_call_47 = nl_fn_11(nl_actual_47_0, nl_actual_47_1, nl_actual_47_2);
        nl_loan_result_45 = nl_call_47;
    }
    const uint8_t nl_local_16 = nl_loan_result_45;
    (void)nl_local_16;
    const uint8_t nl_int_55_0 = nl_local_16;
    const uint8_t nl_int_55_1 = 23;
    const _Bool nl_binary_55 = (_Bool)((uintmax_t)nl_int_55_0 == (uintmax_t)nl_int_55_1);
    if (!(nl_binary_55)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_60_0 = nl_local_1.f0;
    const uint8_t nl_int_60_1 = 99;
    const _Bool nl_binary_60 = (_Bool)((uintmax_t)nl_int_60_0 == (uintmax_t)nl_int_60_1);
    if (!(nl_binary_60)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_65_0 = nl_local_1.f1;
    const uint8_t nl_int_65_1 = 27;
    const _Bool nl_binary_65 = (_Bool)((uintmax_t)nl_int_65_0 == (uintmax_t)nl_int_65_1);
    if (!(nl_binary_65)) {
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
