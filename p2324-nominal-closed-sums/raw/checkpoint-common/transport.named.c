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

typedef struct { uint8_t tag; union { size_t variant_1; }; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 16 && _Alignof(nl_type_11) == 8 && offsetof(nl_type_11, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_11, variant_1) == 8 && sizeof(size_t) == 8 && _Alignof(size_t) == 8, "NewLang payload target layout");
typedef struct { uint8_t tag; union { uint8_t some; }; } nl_type_13;
_Static_assert(sizeof(nl_type_13) == 2 && _Alignof(nl_type_13) == 1 && offsetof(nl_type_13, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_13, some) == 1 && sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1, "NewLang payload target layout");
typedef struct { uint8_t tag; union { size_t variant_2; size_t variant_3; nl_type_11 variant_4; nl_type_13 variant_5; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 24 && _Alignof(nl_type_10) == 8 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_2) == 8 && sizeof(size_t) == 8 && _Alignof(size_t) == 8, "NewLang payload target layout");
_Static_assert(offsetof(nl_type_10, variant_3) == 8 && sizeof(size_t) == 8 && _Alignof(size_t) == 8, "NewLang payload target layout");
_Static_assert(offsetof(nl_type_10, variant_4) == 8 && sizeof(nl_type_11) == 16 && _Alignof(nl_type_11) == 8, "NewLang payload target layout");
_Static_assert(offsetof(nl_type_10, variant_5) == 8 && sizeof(nl_type_13) == 2 && _Alignof(nl_type_13) == 1, "NewLang payload target layout");
typedef struct { uint8_t tag; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 1 && _Alignof(nl_type_12) == 1 && offsetof(nl_type_12, tag) == 0, "NewLang closed sum target layout");
#include <stddef.h>
typedef struct { uint8_t f0; } nl_type_14;
_Static_assert(sizeof(nl_type_14) == 1 && _Alignof(nl_type_14) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_14, f0) == 0, "NewLang nominal field layout");
static size_t nl_fn_17(const size_t nl_local_3);
static nl_type_10 nl_fn_16(const _Bool nl_local_1, const size_t nl_local_2);
static nl_type_10 nl_fn_11(const nl_type_10 nl_local_5);
static size_t nl_fn_10(const nl_type_11 nl_local_16);
static size_t nl_fn_15(const nl_type_13 nl_local_16);
static size_t nl_fn_14(const nl_type_10 nl_local_14);
static size_t nl_fn_13(const nl_type_12 nl_local_28);
static void nl_fn_12(void);

static size_t nl_fn_17(const size_t nl_local_3)
{
    (void)nl_local_3;
    return nl_local_3;
}

static nl_type_10 nl_fn_16(const _Bool nl_local_1, const size_t nl_local_2)
{
    (void)nl_local_1;
    (void)nl_local_2;
    nl_type_10 nl_if_value_1_3;
    if (nl_local_1) {
        const size_t nl_actual_2_0 = nl_local_2;
        const size_t nl_call_2 = nl_fn_17(nl_actual_2_0);
        nl_type_10 nl_result_4 = {.tag = 2, .variant_2 = nl_call_2};
        return nl_result_4;
    } else {
        const size_t nl_actual_2_0 = nl_local_2;
        const size_t nl_call_2 = nl_fn_17(nl_actual_2_0);
        nl_type_10 nl_result_4 = {.tag = 3, .variant_3 = nl_call_2};
        nl_if_value_1_3 = nl_result_4;
    }
    return nl_if_value_1_3;
}

static nl_type_10 nl_fn_11(const nl_type_10 nl_local_5)
{
    (void)nl_local_5;
    const nl_type_10 nl_local_6 = nl_local_5;
    (void)nl_local_6;
    return nl_local_6;
}

static size_t nl_fn_10(const nl_type_11 nl_local_16)
{
    (void)nl_local_16;
    const nl_type_11 nl_matched_1_3 = nl_local_16;
    size_t nl_match_value_1_3;
    switch (nl_matched_1_3.tag) {
    case 1: {
        const size_t nl_local_17 = nl_matched_1_3.variant_1;
        (void)nl_local_17;
        const size_t nl_actual_2_0 = nl_local_17;
        const size_t nl_call_2 = nl_fn_17(nl_actual_2_0);
        nl_match_value_1_3 = nl_call_2;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_3;
}

static size_t nl_fn_15(const nl_type_13 nl_local_16)
{
    (void)nl_local_16;
    const nl_type_13 nl_matched_1_3 = nl_local_16;
    size_t nl_match_value_1_3;
    switch (nl_matched_1_3.tag) {
    case 1: {
        nl_match_value_1_3 = ((size_t)UINTMAX_C(39));
        break;
    }
    case 2: {
        const uint8_t nl_local_17 = nl_matched_1_3.some;
        (void)nl_local_17;
        const uint8_t nl_int_4_0 = nl_local_17;
        const uint8_t nl_int_4_1 = 17;
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
        if (!(nl_binary_4)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        nl_match_value_1_3 = ((size_t)UINTMAX_C(41));
        break;
    }
    default: abort();
    }
    return nl_match_value_1_3;
}

static size_t nl_fn_14(const nl_type_10 nl_local_14)
{
    (void)nl_local_14;
    const nl_type_10 nl_matched_1_3 = nl_local_14;
    size_t nl_match_value_1_3;
    switch (nl_matched_1_3.tag) {
    case 1: {
        nl_match_value_1_3 = ((size_t)UINTMAX_C(23));
        break;
    }
    case 2: {
        const size_t nl_local_15 = nl_matched_1_3.variant_2;
        (void)nl_local_15;
        const size_t nl_actual_2_0 = nl_local_15;
        const size_t nl_call_2 = nl_fn_17(nl_actual_2_0);
        nl_match_value_1_3 = nl_call_2;
        break;
    }
    case 3: {
        const size_t nl_local_15 = nl_matched_1_3.variant_3;
        (void)nl_local_15;
        const _Bool nl_binary_4 = nl_local_15 == ((size_t)UINTMAX_C(71));
        if (!(nl_binary_4)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        nl_match_value_1_3 = ((size_t)UINTMAX_C(83));
        break;
    }
    case 4: {
        const nl_type_11 nl_local_15 = nl_matched_1_3.variant_4;
        (void)nl_local_15;
        const nl_type_11 nl_actual_2_0 = nl_local_15;
        const size_t nl_call_2 = nl_fn_10(nl_actual_2_0);
        nl_match_value_1_3 = nl_call_2;
        break;
    }
    case 5: {
        const nl_type_13 nl_local_15 = nl_matched_1_3.variant_5;
        (void)nl_local_15;
        const nl_type_13 nl_actual_2_0 = nl_local_15;
        const size_t nl_call_2 = nl_fn_15(nl_actual_2_0);
        nl_match_value_1_3 = nl_call_2;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_3;
}

static size_t nl_fn_13(const nl_type_12 nl_local_28)
{
    (void)nl_local_28;
    const nl_type_12 nl_matched_1_3 = nl_local_28;
    size_t nl_match_value_1_3;
    switch (nl_matched_1_3.tag) {
    case 1: {
        nl_match_value_1_3 = ((size_t)UINTMAX_C(101));
        break;
    }
    case 2: {
        nl_match_value_1_3 = ((size_t)UINTMAX_C(103));
        break;
    }
    default: abort();
    }
    return nl_match_value_1_3;
}

static void nl_fn_12(void)
{
    const _Bool nl_binary_5 = ((size_t)UINTMAX_C(1)) < ((size_t)UINTMAX_C(2));
    const _Bool nl_actual_2_0 = nl_binary_5;
    const size_t nl_actual_2_1 = ((size_t)UINTMAX_C(71));
    const nl_type_10 nl_call_2 = nl_fn_16(nl_actual_2_0, nl_actual_2_1);
    const nl_type_10 nl_local_4 = nl_call_2;
    (void)nl_local_4;
    const nl_type_10 nl_actual_9_0 = nl_local_4;
    const nl_type_10 nl_call_9 = nl_fn_11(nl_actual_9_0);
    const nl_type_10 nl_local_7 = nl_call_9;
    (void)nl_local_7;
    const _Bool nl_binary_17 = ((size_t)UINTMAX_C(2)) < ((size_t)UINTMAX_C(1));
    const _Bool nl_actual_14_0 = nl_binary_17;
    const size_t nl_actual_14_1 = ((size_t)UINTMAX_C(71));
    const nl_type_10 nl_call_14 = nl_fn_16(nl_actual_14_0, nl_actual_14_1);
    const nl_type_10 nl_actual_13_0 = nl_call_14;
    const nl_type_10 nl_call_13 = nl_fn_11(nl_actual_13_0);
    const nl_type_10 nl_local_13 = nl_call_13;
    (void)nl_local_13;
    const nl_type_10 nl_actual_21_0 = nl_local_7;
    const size_t nl_call_21 = nl_fn_14(nl_actual_21_0);
    const size_t nl_local_15 = nl_call_21;
    (void)nl_local_15;
    const nl_type_10 nl_actual_25_0 = nl_local_4;
    const size_t nl_call_25 = nl_fn_14(nl_actual_25_0);
    const size_t nl_local_17 = nl_call_25;
    (void)nl_local_17;
    const nl_type_10 nl_actual_29_0 = nl_local_13;
    const size_t nl_call_29 = nl_fn_14(nl_actual_29_0);
    const size_t nl_local_19 = nl_call_29;
    (void)nl_local_19;
    nl_type_10 nl_result_34 = {.tag = 1};
    const nl_type_10 nl_actual_33_0 = nl_result_34;
    const size_t nl_call_33 = nl_fn_14(nl_actual_33_0);
    const size_t nl_local_21 = nl_call_33;
    (void)nl_local_21;
    nl_type_11 nl_result_39 = {.tag = 1, .variant_1 = ((size_t)UINTMAX_C(89))};
    nl_type_10 nl_result_40 = {.tag = 4, .variant_4 = nl_result_39};
    const nl_type_10 nl_actual_37_0 = nl_result_40;
    const size_t nl_call_37 = nl_fn_14(nl_actual_37_0);
    const size_t nl_local_23 = nl_call_37;
    (void)nl_local_23;
    nl_type_13 nl_result_45 = {.tag = 2, .some = 17};
    nl_type_10 nl_result_46 = {.tag = 5, .variant_5 = nl_result_45};
    const nl_type_10 nl_actual_43_0 = nl_result_46;
    const size_t nl_call_43 = nl_fn_14(nl_actual_43_0);
    const size_t nl_local_25 = nl_call_43;
    (void)nl_local_25;
    nl_type_13 nl_result_50 = {.tag = 1};
    nl_type_10 nl_result_51 = {.tag = 5, .variant_5 = nl_result_50};
    const nl_type_10 nl_actual_49_0 = nl_result_51;
    const size_t nl_call_49 = nl_fn_14(nl_actual_49_0);
    const size_t nl_local_27 = nl_call_49;
    (void)nl_local_27;
    nl_type_12 nl_result_55 = {.tag = 2};
    const nl_type_12 nl_actual_54_0 = nl_result_55;
    const size_t nl_call_54 = nl_fn_13(nl_actual_54_0);
    const size_t nl_local_29 = nl_call_54;
    (void)nl_local_29;
    nl_type_12 nl_result_59 = {.tag = 1};
    const nl_type_12 nl_actual_58_0 = nl_result_59;
    const size_t nl_call_58 = nl_fn_13(nl_actual_58_0);
    const size_t nl_local_31 = nl_call_58;
    (void)nl_local_31;
    const uint8_t nl_member_64 = 9;
    const nl_type_14 nl_product_62 = { .f0 = nl_member_64, };
    const nl_type_14 nl_local_32 = nl_product_62;
    (void)nl_local_32;
    const uint8_t nl_local_33 = nl_local_32.f0;
    (void)nl_local_33;
    const _Bool nl_binary_72 = nl_local_15 == ((size_t)UINTMAX_C(71));
    if (!(nl_binary_72)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_77 = nl_local_17 == ((size_t)UINTMAX_C(71));
    if (!(nl_binary_77)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_82 = nl_local_19 == ((size_t)UINTMAX_C(83));
    if (!(nl_binary_82)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_87 = nl_local_21 == ((size_t)UINTMAX_C(23));
    if (!(nl_binary_87)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_92 = nl_local_23 == ((size_t)UINTMAX_C(89));
    if (!(nl_binary_92)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_97 = nl_local_25 == ((size_t)UINTMAX_C(41));
    if (!(nl_binary_97)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_102 = nl_local_27 == ((size_t)UINTMAX_C(39));
    if (!(nl_binary_102)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_107 = nl_local_29 == ((size_t)UINTMAX_C(103));
    if (!(nl_binary_107)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_112 = nl_local_31 == ((size_t)UINTMAX_C(101));
    if (!(nl_binary_112)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_117_0 = nl_local_33;
    const uint8_t nl_int_117_1 = 9;
    const _Bool nl_binary_117 = (_Bool)((uintmax_t)nl_int_117_0 == (uintmax_t)nl_int_117_1);
    if (!(nl_binary_117)) {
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
