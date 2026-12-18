#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
typedef struct { uint8_t f0; size_t f1; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 16 && _Alignof(nl_type_11) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 8, "NewLang nominal field layout");
typedef struct { nl_type_11 f0; uint8_t f1; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 24 && _Alignof(nl_type_12) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 16, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { nl_type_12 variant_2; nl_type_12 variant_3; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 32 && _Alignof(nl_type_10) == 8 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_2) == 8 && sizeof(nl_type_12) == 24 && _Alignof(nl_type_12) == 8, "NewLang payload target layout");
_Static_assert(offsetof(nl_type_10, variant_3) == 8 && sizeof(nl_type_12) == 24 && _Alignof(nl_type_12) == 8, "NewLang payload target layout");
typedef struct { uint8_t tag; union { nl_type_12 some; }; } nl_type_13;
_Static_assert(sizeof(nl_type_13) == 32 && _Alignof(nl_type_13) == 8 && offsetof(nl_type_13, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_13, some) == 8 && sizeof(nl_type_12) == 24 && _Alignof(nl_type_12) == 8, "NewLang payload target layout");
typedef struct { uint8_t tag; union { nl_type_12 ok; nl_type_12 err; }; } nl_type_14;
_Static_assert(sizeof(nl_type_14) == 32 && _Alignof(nl_type_14) == 8 && offsetof(nl_type_14, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_14, ok) == 8 && sizeof(nl_type_12) == 24 && _Alignof(nl_type_12) == 8, "NewLang payload target layout");
_Static_assert(offsetof(nl_type_14, err) == 8 && sizeof(nl_type_12) == 24 && _Alignof(nl_type_12) == 8, "NewLang payload target layout");
static nl_type_10 nl_fn_12(const nl_type_10 nl_local_2);
static nl_type_14 nl_fn_15(const nl_type_10 nl_local_4);
static nl_type_13 nl_fn_10(const nl_type_14 nl_local_5);
static size_t nl_fn_11(const nl_type_12 nl_local_8);
static size_t nl_fn_13(const nl_type_13 nl_local_6);
static void nl_fn_14(void);

static nl_type_10 nl_fn_12(const nl_type_10 nl_local_2)
{
    (void)nl_local_2;
    const nl_type_10 nl_local_3 = nl_local_2;
    (void)nl_local_3;
    return nl_local_3;
}

static nl_type_14 nl_fn_15(const nl_type_10 nl_local_4)
{
    (void)nl_local_4;
    const nl_type_10 nl_matched_1_3 = nl_local_4;
    nl_type_14 nl_match_value_1_3;
    switch (nl_matched_1_3.tag) {
    case 3: {
        const nl_type_12 nl_local_5 = nl_matched_1_3.variant_3;
        (void)nl_local_5;
        nl_type_14 nl_result_3 = {.tag = 2, .err = nl_local_5};
        nl_match_value_1_3 = nl_result_3;
        break;
    }
    case 2: {
        const nl_type_12 nl_local_5 = nl_matched_1_3.variant_2;
        (void)nl_local_5;
        nl_type_14 nl_result_3 = {.tag = 1, .ok = nl_local_5};
        nl_match_value_1_3 = nl_result_3;
        break;
    }
    case 1: {
        const uint8_t nl_member_5 = 2;
        const size_t nl_member_7 = ((size_t)UINTMAX_C(70));
        const nl_type_11 nl_product_3 = { .f0 = nl_member_5, .f1 = nl_member_7, };
        const nl_type_11 nl_member_8 = nl_product_3;
        const uint8_t nl_member_10 = 3;
        const nl_type_12 nl_product_2 = { .f0 = nl_member_8, .f1 = nl_member_10, };
        nl_type_14 nl_result_11 = {.tag = 2, .err = nl_product_2};
        nl_match_value_1_3 = nl_result_11;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_3;
}

static nl_type_13 nl_fn_10(const nl_type_14 nl_local_5)
{
    (void)nl_local_5;
    const nl_type_14 nl_matched_1_3 = nl_local_5;
    nl_type_13 nl_match_value_1_3;
    switch (nl_matched_1_3.tag) {
    case 1: {
        const nl_type_12 nl_local_6 = nl_matched_1_3.ok;
        (void)nl_local_6;
        nl_type_13 nl_result_3 = {.tag = 2, .some = nl_local_6};
        nl_match_value_1_3 = nl_result_3;
        break;
    }
    case 2: {
        nl_type_13 nl_result_2 = {.tag = 1};
        nl_match_value_1_3 = nl_result_2;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_3;
}

static size_t nl_fn_11(const nl_type_12 nl_local_8)
{
    (void)nl_local_8;
    const nl_type_11 nl_local_9 = nl_local_8.f0;
    (void)nl_local_9;
    return nl_local_9.f1;
}

static size_t nl_fn_13(const nl_type_13 nl_local_6)
{
    (void)nl_local_6;
    const nl_type_13 nl_matched_1_3 = nl_local_6;
    size_t nl_match_value_1_3;
    switch (nl_matched_1_3.tag) {
    case 2: {
        const nl_type_12 nl_local_7 = nl_matched_1_3.some;
        (void)nl_local_7;
        const nl_type_12 nl_actual_2_0 = nl_local_7;
        const size_t nl_call_2 = nl_fn_11(nl_actual_2_0);
        nl_match_value_1_3 = nl_call_2;
        break;
    }
    case 1: {
        nl_match_value_1_3 = ((size_t)UINTMAX_C(13));
        break;
    }
    default: abort();
    }
    return nl_match_value_1_3;
}

static void nl_fn_14(void)
{
    const uint8_t nl_member_5 = 11;
    const size_t nl_member_7 = ((size_t)UINTMAX_C(513));
    const nl_type_11 nl_product_3 = { .f0 = nl_member_5, .f1 = nl_member_7, };
    const nl_type_11 nl_member_8 = nl_product_3;
    const uint8_t nl_member_10 = 17;
    const nl_type_12 nl_product_2 = { .f0 = nl_member_8, .f1 = nl_member_10, };
    const nl_type_12 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    nl_type_10 nl_result_18 = {.tag = 2, .variant_2 = nl_local_1};
    const nl_type_10 nl_actual_16_0 = nl_result_18;
    const nl_type_10 nl_call_16 = nl_fn_12(nl_actual_16_0);
    const nl_type_10 nl_actual_15_0 = nl_call_16;
    const nl_type_14 nl_call_15 = nl_fn_15(nl_actual_15_0);
    const nl_type_14 nl_actual_14_0 = nl_call_15;
    const nl_type_13 nl_call_14 = nl_fn_10(nl_actual_14_0);
    const nl_type_13 nl_actual_13_0 = nl_call_14;
    const size_t nl_call_13 = nl_fn_13(nl_actual_13_0);
    const size_t nl_local_7 = nl_call_13;
    (void)nl_local_7;
    nl_type_10 nl_result_26 = {.tag = 3, .variant_3 = nl_local_1};
    const nl_type_10 nl_actual_24_0 = nl_result_26;
    const nl_type_10 nl_call_24 = nl_fn_12(nl_actual_24_0);
    const nl_type_10 nl_actual_23_0 = nl_call_24;
    const nl_type_14 nl_call_23 = nl_fn_15(nl_actual_23_0);
    const nl_type_14 nl_actual_22_0 = nl_call_23;
    const nl_type_13 nl_call_22 = nl_fn_10(nl_actual_22_0);
    const nl_type_13 nl_actual_21_0 = nl_call_22;
    const size_t nl_call_21 = nl_fn_13(nl_actual_21_0);
    const size_t nl_local_13 = nl_call_21;
    (void)nl_local_13;
    nl_type_10 nl_result_32 = {.tag = 1};
    const nl_type_10 nl_actual_31_0 = nl_result_32;
    const nl_type_14 nl_call_31 = nl_fn_15(nl_actual_31_0);
    const nl_type_14 nl_actual_30_0 = nl_call_31;
    const nl_type_13 nl_call_30 = nl_fn_10(nl_actual_30_0);
    const nl_type_13 nl_actual_29_0 = nl_call_30;
    const size_t nl_call_29 = nl_fn_13(nl_actual_29_0);
    const size_t nl_local_17 = nl_call_29;
    (void)nl_local_17;
    const nl_type_12 nl_actual_35_0 = nl_local_1;
    const size_t nl_call_35 = nl_fn_11(nl_actual_35_0);
    const size_t nl_local_20 = nl_call_35;
    (void)nl_local_20;
    const uint8_t nl_local_21 = nl_local_1.f1;
    (void)nl_local_21;
    const _Bool nl_binary_44 = nl_local_7 == ((size_t)UINTMAX_C(513));
    if (!(nl_binary_44)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_49 = nl_local_13 == ((size_t)UINTMAX_C(13));
    if (!(nl_binary_49)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_54 = nl_local_17 == ((size_t)UINTMAX_C(13));
    if (!(nl_binary_54)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_59 = nl_local_20 == ((size_t)UINTMAX_C(513));
    if (!(nl_binary_59)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_64_0 = nl_local_21;
    const uint8_t nl_int_64_1 = 17;
    const _Bool nl_binary_64 = (_Bool)((uintmax_t)nl_int_64_0 == (uintmax_t)nl_int_64_1);
    if (!(nl_binary_64)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_14();
    return 0;
}
