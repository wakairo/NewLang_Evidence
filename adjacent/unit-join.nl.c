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
static void nl_fn_11(uint8_t *const nl_local_3, const nl_type_10 nl_local_4, const _Bool nl_local_5);
static void nl_fn_10(void);

static void nl_fn_11(uint8_t *const nl_local_3, const nl_type_10 nl_local_4, const _Bool nl_local_5)
{
    (void)nl_local_3;
    (void)nl_local_4;
    (void)nl_local_5;
    const nl_type_10 nl_matched_1_3 = nl_local_4;
    switch (nl_matched_1_3.tag) {
    case 1: {
        const uint8_t nl_incoming_2 = 51;
        const uint8_t nl_replace_old_2 = *nl_local_3;
        *nl_local_3 = nl_incoming_2;
        const uint8_t nl_local_6 = nl_replace_old_2;
        (void)nl_local_6;
        break;
    }
    case 2: {
        const uint8_t nl_incoming_2 = 63;
        const uint8_t nl_replace_old_2 = *nl_local_3;
        *nl_local_3 = nl_incoming_2;
        const uint8_t nl_local_6 = nl_replace_old_2;
        (void)nl_local_6;
        break;
    }
    case 3: {
        const uint8_t nl_incoming_2 = 75;
        const uint8_t nl_replace_old_2 = *nl_local_3;
        *nl_local_3 = nl_incoming_2;
        const uint8_t nl_local_6 = nl_replace_old_2;
        (void)nl_local_6;
        break;
    }
    default: abort();
    }
    return;
}

static void nl_fn_10(void)
{
    const uint8_t nl_member_4 = 23;
    const uint8_t nl_member_6 = 27;
    const nl_type_11 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    nl_type_11 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    {
        uint8_t *const nl_local_2 = &nl_local_1.f0;
        (void)nl_local_2;
        uint8_t *const nl_actual_11_0 = nl_local_2;
        nl_type_10 nl_result_13 = {.tag = 1};
        const nl_type_10 nl_actual_11_1 = nl_result_13;
        const _Bool nl_actual_11_2 = ((_Bool)1);
        nl_fn_11(nl_actual_11_0, nl_actual_11_1, nl_actual_11_2);
    }
    const uint8_t nl_int_19_0 = nl_local_1.f0;
    const uint8_t nl_int_19_1 = 51;
    const _Bool nl_binary_19 = (_Bool)((uintmax_t)nl_int_19_0 == (uintmax_t)nl_int_19_1);
    if (!(nl_binary_19)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_24_0 = nl_local_1.f1;
    const uint8_t nl_int_24_1 = 27;
    const _Bool nl_binary_24 = (_Bool)((uintmax_t)nl_int_24_0 == (uintmax_t)nl_int_24_1);
    if (!(nl_binary_24)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_member_29 = 23;
    const uint8_t nl_member_31 = 27;
    const nl_type_11 nl_product_27 = { .f0 = nl_member_29, .f1 = nl_member_31, };
    nl_type_11 nl_local_7 = nl_product_27;
    (void)nl_local_7;
    {
        uint8_t *const nl_local_8 = &nl_local_7.f0;
        (void)nl_local_8;
        uint8_t *const nl_actual_36_0 = nl_local_8;
        nl_type_10 nl_result_38 = {.tag = 2};
        const nl_type_10 nl_actual_36_1 = nl_result_38;
        const _Bool nl_actual_36_2 = ((_Bool)1);
        nl_fn_11(nl_actual_36_0, nl_actual_36_1, nl_actual_36_2);
    }
    const uint8_t nl_int_44_0 = nl_local_7.f0;
    const uint8_t nl_int_44_1 = 63;
    const _Bool nl_binary_44 = (_Bool)((uintmax_t)nl_int_44_0 == (uintmax_t)nl_int_44_1);
    if (!(nl_binary_44)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_49_0 = nl_local_7.f1;
    const uint8_t nl_int_49_1 = 27;
    const _Bool nl_binary_49 = (_Bool)((uintmax_t)nl_int_49_0 == (uintmax_t)nl_int_49_1);
    if (!(nl_binary_49)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_member_54 = 23;
    const uint8_t nl_member_56 = 27;
    const nl_type_11 nl_product_52 = { .f0 = nl_member_54, .f1 = nl_member_56, };
    nl_type_11 nl_local_13 = nl_product_52;
    (void)nl_local_13;
    {
        uint8_t *const nl_local_14 = &nl_local_13.f0;
        (void)nl_local_14;
        uint8_t *const nl_actual_61_0 = nl_local_14;
        nl_type_10 nl_result_63 = {.tag = 3};
        const nl_type_10 nl_actual_61_1 = nl_result_63;
        const _Bool nl_actual_61_2 = ((_Bool)1);
        nl_fn_11(nl_actual_61_0, nl_actual_61_1, nl_actual_61_2);
    }
    const uint8_t nl_int_69_0 = nl_local_13.f0;
    const uint8_t nl_int_69_1 = 75;
    const _Bool nl_binary_69 = (_Bool)((uintmax_t)nl_int_69_0 == (uintmax_t)nl_int_69_1);
    if (!(nl_binary_69)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_74_0 = nl_local_13.f1;
    const uint8_t nl_int_74_1 = 27;
    const _Bool nl_binary_74 = (_Bool)((uintmax_t)nl_int_74_0 == (uintmax_t)nl_int_74_1);
    if (!(nl_binary_74)) {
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
