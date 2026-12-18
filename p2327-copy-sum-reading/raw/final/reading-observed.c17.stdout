#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
typedef struct { uint8_t f0; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 1 && _Alignof(nl_type_11) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
typedef struct { uint8_t f0; uint8_t f1; uint8_t f2; uint8_t f3; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 4 && _Alignof(nl_type_12) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 1, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f2) == 2, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f3) == 3, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { nl_type_11 variant_2; nl_type_11 variant_3; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_2) == 1 && sizeof(nl_type_11) == 1 && _Alignof(nl_type_11) == 1, "NewLang payload target layout");
_Static_assert(offsetof(nl_type_10, variant_3) == 1 && sizeof(nl_type_11) == 1 && _Alignof(nl_type_11) == 1, "NewLang payload target layout");
static nl_type_10 nl_fn_12(const uint8_t nl_local_1);
static nl_type_12 nl_fn_13(nl_type_10 nl_local_3);
static void nl_fn_10(void);

static nl_type_10 nl_fn_12(const uint8_t nl_local_1)
{
    (void)nl_local_1;
    const uint8_t nl_member_4 = nl_local_1;
    const nl_type_11 nl_product_2 = { .f0 = nl_member_4, };
    nl_type_10 nl_result_5 = {.tag = 2, .variant_2 = nl_product_2};
    return nl_result_5;
}

static nl_type_12 nl_fn_13(nl_type_10 nl_local_3)
{
    (void)nl_local_3;
    uint8_t nl_loan_result_2;
    {
        nl_type_10 *const nl_local_4 = &nl_local_3;
        (void)nl_local_4;
        nl_type_10 *const nl_matched_2_5 = nl_local_4;
        uint8_t nl_match_value_2_5;
        switch (nl_matched_2_5->tag) {
        case 3: {
            nl_type_11 *const nl_local_5 = &nl_matched_2_5->variant_3;
            (void)nl_local_5;
            const nl_type_11 nl_read_3 = *nl_local_5;
            const nl_type_11 nl_local_6 = nl_read_3;
            (void)nl_local_6;
            nl_match_value_2_5 = nl_local_6.f0;
            break;
        }
        case 1: {
            nl_match_value_2_5 = 0;
            break;
        }
        case 2: {
            nl_type_11 *const nl_local_5 = &nl_matched_2_5->variant_2;
            (void)nl_local_5;
            const uint8_t nl_member_6 = 3;
            const nl_type_11 nl_product_4 = { .f0 = nl_member_6, };
            const nl_type_11 nl_incoming_2 = nl_product_4;
            const nl_type_11 nl_replace_old_2 = *nl_local_5;
            *nl_local_5 = nl_incoming_2;
            const nl_type_11 nl_local_6 = nl_replace_old_2;
            (void)nl_local_6;
            nl_match_value_2_5 = nl_local_6.f0;
            break;
        }
        default: abort();
        }
        nl_loan_result_2 = nl_match_value_2_5;
    }
    const uint8_t nl_local_7 = nl_loan_result_2;
    (void)nl_local_7;
    nl_type_10 nl_loan_result_17;
    {
        nl_type_10 *const nl_local_8 = &nl_local_3;
        (void)nl_local_8;
        const uint8_t nl_member_23 = 4;
        const nl_type_11 nl_product_21 = { .f0 = nl_member_23, };
        nl_type_10 nl_result_24 = {.tag = 2, .variant_2 = nl_product_21};
        const nl_type_10 nl_incoming_19 = nl_result_24;
        const nl_type_10 nl_replace_old_19 = *nl_local_8;
        *nl_local_8 = nl_incoming_19;
        nl_loan_result_17 = nl_replace_old_19;
    }
    const nl_type_10 nl_local_9 = nl_loan_result_17;
    (void)nl_local_9;
    const nl_type_10 nl_matched_1_28 = nl_local_9;
    uint8_t nl_match_value_1_28;
    switch (nl_matched_1_28.tag) {
    case 1: {
        nl_match_value_1_28 = 1;
        break;
    }
    case 2: {
        nl_match_value_1_28 = 2;
        break;
    }
    case 3: {
        nl_match_value_1_28 = 3;
        break;
    }
    default: abort();
    }
    const uint8_t nl_local_10 = nl_match_value_1_28;
    (void)nl_local_10;
    const nl_type_10 nl_matched_1_32 = nl_local_9;
    uint8_t nl_match_value_1_32;
    switch (nl_matched_1_32.tag) {
    case 1: {
        nl_match_value_1_32 = 0;
        break;
    }
    case 2: {
        const nl_type_11 nl_local_11 = nl_matched_1_32.variant_2;
        (void)nl_local_11;
        nl_match_value_1_32 = nl_local_11.f0;
        break;
    }
    case 3: {
        const nl_type_11 nl_local_11 = nl_matched_1_32.variant_3;
        (void)nl_local_11;
        nl_match_value_1_32 = nl_local_11.f0;
        break;
    }
    default: abort();
    }
    const uint8_t nl_local_11 = nl_match_value_1_32;
    (void)nl_local_11;
    uint8_t nl_loan_result_35;
    {
        const nl_type_10 *const nl_local_12 = &nl_local_3;
        (void)nl_local_12;
        const nl_type_10 *const nl_matched_2_38 = nl_local_12;
        uint8_t nl_match_value_2_38;
        switch (nl_matched_2_38->tag) {
        case 2: {
            const nl_type_11 *const nl_local_13 = &nl_matched_2_38->variant_2;
            (void)nl_local_13;
            const nl_type_11 nl_read_3 = *nl_local_13;
            const nl_type_11 nl_local_14 = nl_read_3;
            (void)nl_local_14;
            nl_match_value_2_38 = nl_local_14.f0;
            break;
        }
        case 1: {
            nl_match_value_2_38 = 0;
            break;
        }
        case 3: {
            const nl_type_11 *const nl_local_13 = &nl_matched_2_38->variant_3;
            (void)nl_local_13;
            const nl_type_11 nl_read_3 = *nl_local_13;
            const nl_type_11 nl_local_14 = nl_read_3;
            (void)nl_local_14;
            nl_match_value_2_38 = nl_local_14.f0;
            break;
        }
        default: abort();
        }
        nl_loan_result_35 = nl_match_value_2_38;
    }
    const uint8_t nl_local_15 = nl_loan_result_35;
    (void)nl_local_15;
    const uint8_t nl_member_49 = nl_local_7;
    const uint8_t nl_member_51 = nl_local_10;
    const uint8_t nl_member_53 = nl_local_11;
    const uint8_t nl_member_55 = nl_local_15;
    const nl_type_12 nl_product_47 = { .f0 = nl_member_49, .f1 = nl_member_51, .f2 = nl_member_53, .f3 = nl_member_55, };
    return nl_product_47;
}

static void nl_fn_10(void)
{
    const uint8_t nl_actual_2_0 = 2;
    const nl_type_10 nl_call_2 = nl_fn_12(nl_actual_2_0);
    const nl_type_10 nl_local_2 = nl_call_2;
    (void)nl_local_2;
    const nl_type_10 nl_actual_6_0 = nl_local_2;
    const nl_type_12 nl_call_6 = nl_fn_13(nl_actual_6_0);
    const nl_type_12 nl_local_16 = nl_call_6;
    (void)nl_local_16;
    const nl_type_10 nl_matched_1_11 = nl_local_2;
    uint8_t nl_match_value_1_11;
    switch (nl_matched_1_11.tag) {
    case 2: {
        const nl_type_11 nl_local_17 = nl_matched_1_11.variant_2;
        (void)nl_local_17;
        nl_match_value_1_11 = nl_local_17.f0;
        break;
    }
    case 3: {
        const nl_type_11 nl_local_17 = nl_matched_1_11.variant_3;
        (void)nl_local_17;
        nl_match_value_1_11 = nl_local_17.f0;
        break;
    }
    case 1: {
        nl_match_value_1_11 = 0;
        break;
    }
    default: abort();
    }
    const uint8_t nl_local_17 = nl_match_value_1_11;
    (void)nl_local_17;
    const uint8_t nl_member_17 = 7;
    const nl_type_11 nl_product_15 = { .f0 = nl_member_17, };
    nl_type_10 nl_result_18 = {.tag = 3, .variant_3 = nl_product_15};
    const nl_type_10 nl_actual_14_0 = nl_result_18;
    const nl_type_12 nl_call_14 = nl_fn_13(nl_actual_14_0);
    const nl_type_12 nl_local_31 = nl_call_14;
    (void)nl_local_31;
    nl_type_10 nl_result_22 = {.tag = 1};
    const nl_type_10 nl_actual_21_0 = nl_result_22;
    const nl_type_12 nl_call_21 = nl_fn_13(nl_actual_21_0);
    const nl_type_12 nl_local_43 = nl_call_21;
    (void)nl_local_43;
    const uint8_t nl_local_44 = nl_local_16.f0;
    (void)nl_local_44;
    const uint8_t nl_local_45 = nl_local_16.f1;
    (void)nl_local_45;
    const uint8_t nl_local_46 = nl_local_16.f2;
    (void)nl_local_46;
    const uint8_t nl_local_47 = nl_local_16.f3;
    (void)nl_local_47;
    const uint8_t nl_local_48 = nl_local_31.f0;
    (void)nl_local_48;
    const uint8_t nl_local_49 = nl_local_31.f1;
    (void)nl_local_49;
    const uint8_t nl_local_50 = nl_local_31.f2;
    (void)nl_local_50;
    const uint8_t nl_local_51 = nl_local_31.f3;
    (void)nl_local_51;
    const uint8_t nl_local_52 = nl_local_43.f0;
    (void)nl_local_52;
    const uint8_t nl_local_53 = nl_local_43.f1;
    (void)nl_local_53;
    const uint8_t nl_local_54 = nl_local_43.f2;
    (void)nl_local_54;
    const uint8_t nl_local_55 = nl_local_43.f3;
    (void)nl_local_55;
    const uint8_t nl_int_63_0 = nl_local_44;
    const uint8_t nl_int_63_1 = 2;
    const _Bool nl_binary_63 = (_Bool)((uintmax_t)nl_int_63_0 == (uintmax_t)nl_int_63_1);
    if (!(nl_binary_63)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_68_0 = nl_local_45;
    const uint8_t nl_int_68_1 = 2;
    const _Bool nl_binary_68 = (_Bool)((uintmax_t)nl_int_68_0 == (uintmax_t)nl_int_68_1);
    if (!(nl_binary_68)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_73_0 = nl_local_46;
    const uint8_t nl_int_73_1 = 3;
    const _Bool nl_binary_73 = (_Bool)((uintmax_t)nl_int_73_0 == (uintmax_t)nl_int_73_1);
    if (!(nl_binary_73)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_78_0 = nl_local_47;
    const uint8_t nl_int_78_1 = 4;
    const _Bool nl_binary_78 = (_Bool)((uintmax_t)nl_int_78_0 == (uintmax_t)nl_int_78_1);
    if (!(nl_binary_78)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_83_0 = nl_local_17;
    const uint8_t nl_int_83_1 = 2;
    const _Bool nl_binary_83 = (_Bool)((uintmax_t)nl_int_83_0 == (uintmax_t)nl_int_83_1);
    if (!(nl_binary_83)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_88_0 = nl_local_48;
    const uint8_t nl_int_88_1 = 7;
    const _Bool nl_binary_88 = (_Bool)((uintmax_t)nl_int_88_0 == (uintmax_t)nl_int_88_1);
    if (!(nl_binary_88)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_93_0 = nl_local_49;
    const uint8_t nl_int_93_1 = 3;
    const _Bool nl_binary_93 = (_Bool)((uintmax_t)nl_int_93_0 == (uintmax_t)nl_int_93_1);
    if (!(nl_binary_93)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_98_0 = nl_local_50;
    const uint8_t nl_int_98_1 = 7;
    const _Bool nl_binary_98 = (_Bool)((uintmax_t)nl_int_98_0 == (uintmax_t)nl_int_98_1);
    if (!(nl_binary_98)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_103_0 = nl_local_51;
    const uint8_t nl_int_103_1 = 4;
    const _Bool nl_binary_103 = (_Bool)((uintmax_t)nl_int_103_0 == (uintmax_t)nl_int_103_1);
    if (!(nl_binary_103)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_108_0 = nl_local_52;
    const uint8_t nl_int_108_1 = 0;
    const _Bool nl_binary_108 = (_Bool)((uintmax_t)nl_int_108_0 == (uintmax_t)nl_int_108_1);
    if (!(nl_binary_108)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_113_0 = nl_local_53;
    const uint8_t nl_int_113_1 = 1;
    const _Bool nl_binary_113 = (_Bool)((uintmax_t)nl_int_113_0 == (uintmax_t)nl_int_113_1);
    if (!(nl_binary_113)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_118_0 = nl_local_54;
    const uint8_t nl_int_118_1 = 0;
    const _Bool nl_binary_118 = (_Bool)((uintmax_t)nl_int_118_0 == (uintmax_t)nl_int_118_1);
    if (!(nl_binary_118)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_123_0 = nl_local_55;
    const uint8_t nl_int_123_1 = 4;
    const _Bool nl_binary_123 = (_Bool)((uintmax_t)nl_int_123_0 == (uintmax_t)nl_int_123_1);
    if (!(nl_binary_123)) {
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
