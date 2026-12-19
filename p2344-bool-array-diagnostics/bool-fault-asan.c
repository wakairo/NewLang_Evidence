#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(sizeof(_Bool) == 1 && _Alignof(_Bool) == 1, "NewLang bool target layout");
typedef struct { _Bool f0; _Bool f1; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 2 && _Alignof(nl_type_11) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 1, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { uint8_t variant_1; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_1) == 1 && sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1, "NewLang payload target layout");
static _Bool nl_fn_10(const _Bool nl_local_5);
static uint8_t nl_fn_11(const nl_type_10 nl_local_10);
static void nl_fn_12(void);

static _Bool nl_fn_10(const _Bool nl_local_5)
{
    (void)nl_local_5;
    _Bool nl_if_value_1_3;
    if (nl_local_5) {
        return ((_Bool)0);
    } else {
        nl_if_value_1_3 = ((_Bool)1);
    }
    return nl_if_value_1_3;
}

static uint8_t nl_fn_11(const nl_type_10 nl_local_10)
{
    (void)nl_local_10;
    const nl_type_10 nl_matched_1_3 = nl_local_10;
    uint8_t nl_match_value_1_3;
    switch (nl_matched_1_3.tag) {
    case 1: {
        const uint8_t nl_local_11 = nl_matched_1_3.variant_1;
        (void)nl_local_11;
        nl_match_value_1_3 = nl_local_11;
        break;
    }
    case 2: {
        nl_match_value_1_3 = 11;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_3;
}

static void nl_fn_12(void)
{
    const _Bool nl_local_1 = ((_Bool)1);
    (void)nl_local_1;
    const _Bool nl_local_2 = ((_Bool)0);
    (void)nl_local_2;
    (void)((_Bool)1);
    (void)((_Bool)0);
    const _Bool nl_member_14 = nl_local_1;
    const _Bool nl_member_16 = nl_local_2;
    const nl_type_11 nl_product_12 = { .f0 = nl_member_14, .f1 = nl_member_16, };
    const nl_type_11 nl_local_3 = nl_product_12;
    (void)nl_local_3;
    const _Bool nl_local_4 = nl_local_3.f1;
    (void)nl_local_4;
    const _Bool nl_actual_22_0 = nl_local_4;
    const _Bool nl_call_22 = nl_fn_10(nl_actual_22_0);
    const _Bool nl_local_6 = nl_call_22;
    (void)nl_local_6;
    const _Bool nl_actual_26_0 = nl_local_3.f0;
    const _Bool nl_call_26 = nl_fn_10(nl_actual_26_0);
    const _Bool nl_local_8 = nl_call_26;
    (void)nl_local_8;
    _Bool nl_if_value_1_31;
    if (nl_local_8) {
        nl_if_value_1_31 = ((_Bool)0);
    } else {
        nl_if_value_1_31 = ((_Bool)1);
    }
    const _Bool nl_local_9 = nl_if_value_1_31;
    (void)nl_local_9;
    nl_type_10 nl_result_36 = {.tag = 1, .variant_1 = 42};
    const nl_type_10 nl_actual_34_0 = nl_result_36;
    const uint8_t nl_call_34 = nl_fn_11(nl_actual_34_0);
    const uint8_t nl_local_11 = nl_call_34;
    (void)nl_local_11;
    nl_type_10 nl_result_40 = {.tag = 2};
    const nl_type_10 nl_actual_39_0 = nl_result_40;
    const uint8_t nl_call_39 = nl_fn_11(nl_actual_39_0);
    const uint8_t nl_local_13 = nl_call_39;
    (void)nl_local_13;
    if (!(((_Bool)1))) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    if (!(nl_local_3.f0)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    _Bool nl_if_value_1_50;
    if (nl_local_6) {
        nl_if_value_1_50 = nl_local_9;
    } else {
        nl_if_value_1_50 = 0;
    }
    if (!(nl_if_value_1_50)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_55_0 = nl_local_11;
    const uint8_t nl_int_55_1 = 42;
    const _Bool nl_binary_55 = (_Bool)((uintmax_t)nl_int_55_0 == (uintmax_t)nl_int_55_1);
    if (!(nl_binary_55)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_60_0 = nl_local_13;
    const uint8_t nl_int_60_1 = 11;
    const _Bool nl_binary_60 = (_Bool)((uintmax_t)nl_int_60_0 == (uintmax_t)nl_int_60_1);
    if (!(nl_binary_60)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_12();
    return 0;
}
