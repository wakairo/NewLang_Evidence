#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
typedef struct { uintptr_t f0, f1; } nl_grant_bundle;
/* Preserve actual allocator outcomes through host optimization. */
static void *(*volatile nl_allocate_one)(size_t) = malloc;
static void (*volatile nl_release_one)(void *) = free;
typedef struct { uint8_t tag; union { uintptr_t some; }; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 16 && _Alignof(nl_type_12) == 8 && offsetof(nl_type_12, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_12, some) == 8 && sizeof(uintptr_t) == 8 && _Alignof(uintptr_t) == 8, "NewLang payload target layout");
typedef struct { nl_type_12 f0; nl_type_12 f1; uint8_t f2; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 40 && _Alignof(nl_type_10) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 16, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f2) == 32, "NewLang nominal field layout");
static void nl_fn_10(const uintptr_t nl_local_24, const nl_type_12 nl_local_25, const uint8_t nl_local_26);
static void nl_fn_12(const uintptr_t nl_local_55, const uint8_t nl_local_56);
static void nl_fn_11(void);

static void nl_fn_10(const uintptr_t nl_local_24, const nl_type_12 nl_local_25, const uint8_t nl_local_26)
{
    (void)nl_local_24;
    (void)nl_local_25;
    (void)nl_local_26;
    const nl_type_12 nl_matched_1_3 = nl_local_25;
    switch (nl_matched_1_3.tag) {
    case 1: {
        nl_type_10 *const nl_grant_ref_4 = (nl_type_10 *)nl_local_24;
        nl_type_10 *const nl_local_27 = nl_grant_ref_4;
        (void)nl_local_27;
        nl_type_12 *const nl_field_ref_9 = &(nl_local_27->f1);
        nl_type_12 nl_result_10 = {.tag = 1};
        const nl_type_12 nl_incoming_7 = nl_result_10;
        const nl_type_12 nl_replace_old_7 = *nl_field_ref_9;
        *nl_field_ref_9 = nl_incoming_7;
        const nl_type_12 nl_local_28 = nl_replace_old_7;
        (void)nl_local_28;
        nl_type_12 *const nl_field_ref_15 = &(nl_local_27->f0);
        nl_type_12 nl_result_16 = {.tag = 1};
        const nl_type_12 nl_incoming_13 = nl_result_16;
        const nl_type_12 nl_replace_old_13 = *nl_field_ref_15;
        *nl_field_ref_15 = nl_incoming_13;
        const nl_type_12 nl_local_29 = nl_replace_old_13;
        (void)nl_local_29;
        break;
    }
    case 2: {
        const uintptr_t nl_local_27 = nl_matched_1_3.some;
        (void)nl_local_27;
        nl_type_10 *const nl_grant_ref_4 = (nl_type_10 *)nl_local_27;
        nl_type_10 *const nl_local_28 = nl_grant_ref_4;
        (void)nl_local_28;
        nl_type_10 *const nl_grant_ref_9 = (nl_type_10 *)nl_local_24;
        nl_type_10 *const nl_local_29 = nl_grant_ref_9;
        (void)nl_local_29;
        nl_type_12 *const nl_field_ref_14 = &(nl_local_29->f0);
        nl_type_12 *const nl_field_ref_16 = &(nl_local_28->f0);
        const nl_type_12 nl_read_17 = *nl_field_ref_16;
        const nl_type_12 nl_incoming_12 = nl_read_17;
        const nl_type_12 nl_replace_old_12 = *nl_field_ref_14;
        *nl_field_ref_14 = nl_incoming_12;
        const nl_type_12 nl_local_30 = nl_replace_old_12;
        (void)nl_local_30;
        nl_type_12 *const nl_field_ref_22 = &(nl_local_29->f1);
        nl_type_12 nl_result_24 = {.tag = 2, .some = nl_local_27};
        const nl_type_12 nl_incoming_20 = nl_result_24;
        const nl_type_12 nl_replace_old_20 = *nl_field_ref_22;
        *nl_field_ref_22 = nl_incoming_20;
        const nl_type_12 nl_local_31 = nl_replace_old_20;
        (void)nl_local_31;
        nl_type_12 *const nl_field_ref_29 = &(nl_local_28->f0);
        nl_type_12 nl_result_31 = {.tag = 2, .some = nl_local_24};
        const nl_type_12 nl_incoming_27 = nl_result_31;
        const nl_type_12 nl_replace_old_27 = *nl_field_ref_29;
        *nl_field_ref_29 = nl_incoming_27;
        const nl_type_12 nl_local_32 = nl_replace_old_27;
        (void)nl_local_32;
        nl_type_12 *const nl_field_ref_35 = &(nl_local_29->f0);
        const nl_type_12 nl_read_36 = *nl_field_ref_35;
        const nl_type_12 nl_matched_2_37 = nl_read_36;
        switch (nl_matched_2_37.tag) {
        case 1: {
            break;
        }
        case 2: {
            const uintptr_t nl_local_33 = nl_matched_2_37.some;
            (void)nl_local_33;
            nl_type_10 *const nl_grant_ref_4 = (nl_type_10 *)nl_local_33;
            nl_type_10 *const nl_local_34 = nl_grant_ref_4;
            (void)nl_local_34;
            nl_type_12 *const nl_field_ref_9 = &(nl_local_34->f1);
            nl_type_12 nl_result_11 = {.tag = 2, .some = nl_local_24};
            const nl_type_12 nl_incoming_7 = nl_result_11;
            const nl_type_12 nl_replace_old_7 = *nl_field_ref_9;
            *nl_field_ref_9 = nl_incoming_7;
            const nl_type_12 nl_local_35 = nl_replace_old_7;
            (void)nl_local_35;
            break;
        }
        default: abort();
        }
        break;
    }
    default: abort();
    }
    return;
}

static void nl_fn_12(const uintptr_t nl_local_55, const uint8_t nl_local_56)
{
    (void)nl_local_55;
    (void)nl_local_56;
    const nl_type_10 *const nl_grant_ref_4 = (const nl_type_10 *)nl_local_55;
    const nl_type_10 *const nl_local_57 = nl_grant_ref_4;
    (void)nl_local_57;
    const nl_type_12 *const nl_field_ref_8 = &(nl_local_57->f0);
    const nl_type_12 nl_read_9 = *nl_field_ref_8;
    const nl_type_12 nl_local_58 = nl_read_9;
    (void)nl_local_58;
    const nl_type_12 *const nl_field_ref_13 = &(nl_local_57->f1);
    const nl_type_12 nl_read_14 = *nl_field_ref_13;
    const nl_type_12 nl_local_59 = nl_read_14;
    (void)nl_local_59;
    const nl_type_12 nl_matched_1_18 = nl_local_58;
    switch (nl_matched_1_18.tag) {
    case 1: {
        break;
    }
    case 2: {
        const uintptr_t nl_local_60 = nl_matched_1_18.some;
        (void)nl_local_60;
        nl_type_10 *const nl_grant_ref_4 = (nl_type_10 *)nl_local_60;
        nl_type_10 *const nl_local_61 = nl_grant_ref_4;
        (void)nl_local_61;
        nl_type_12 *const nl_field_ref_9 = &(nl_local_61->f1);
        const nl_type_12 nl_incoming_7 = nl_local_59;
        const nl_type_12 nl_replace_old_7 = *nl_field_ref_9;
        *nl_field_ref_9 = nl_incoming_7;
        const nl_type_12 nl_local_62 = nl_replace_old_7;
        (void)nl_local_62;
        break;
    }
    default: abort();
    }
    const nl_type_12 nl_matched_1_21 = nl_local_59;
    switch (nl_matched_1_21.tag) {
    case 1: {
        break;
    }
    case 2: {
        const uintptr_t nl_local_60 = nl_matched_1_21.some;
        (void)nl_local_60;
        nl_type_10 *const nl_grant_ref_4 = (nl_type_10 *)nl_local_60;
        nl_type_10 *const nl_local_61 = nl_grant_ref_4;
        (void)nl_local_61;
        nl_type_12 *const nl_field_ref_9 = &(nl_local_61->f0);
        const nl_type_12 nl_incoming_7 = nl_local_58;
        const nl_type_12 nl_replace_old_7 = *nl_field_ref_9;
        *nl_field_ref_9 = nl_incoming_7;
        const nl_type_12 nl_local_62 = nl_replace_old_7;
        (void)nl_local_62;
        break;
    }
    default: abort();
    }
    return;
}

static void nl_fn_11(void)
{
    _Static_assert(sizeof(nl_type_10) == 40 && _Alignof(nl_type_10) == 8 && _Alignof(max_align_t) >= 8, "grant layout");
    const uintptr_t nl_grant_3 = (uintptr_t)nl_allocate_one(sizeof(nl_type_10));
    if (!nl_grant_3) {
    } else {
        const nl_grant_bundle nl_local_1 = {nl_grant_3, nl_grant_3};
        (void)nl_local_1;
        const uint8_t nl_local_2 = 0;
        (void)nl_local_2;
        const nl_grant_bundle nl_pattern_7 = nl_local_1;
        const uintptr_t nl_local_3 = nl_pattern_7.f0;
        (void)nl_local_3;
        const uintptr_t nl_local_4 = nl_pattern_7.f1;
        (void)nl_local_4;
        const uintptr_t nl_local_5 = nl_local_3;
        (void)nl_local_5;
        const uintptr_t nl_local_6 = nl_local_4;
        (void)nl_local_6;
        uintptr_t nl_loan_result_17;
        {
            nl_type_12 nl_result_22 = {.tag = 1};
            const nl_type_12 nl_member_23 = nl_result_22;
            nl_type_12 nl_result_24 = {.tag = 1};
            const nl_type_12 nl_member_25 = nl_result_24;
            const uint8_t nl_member_27 = 1;
            const nl_type_10 nl_product_21 = { .f0 = nl_member_23, .f1 = nl_member_25, .f2 = nl_member_27, };
            *(nl_type_10 *)nl_local_6 = nl_product_21;
            nl_loan_result_17 = nl_local_6;
        }
        const uintptr_t nl_local_8 = nl_loan_result_17;
        (void)nl_local_8;
        _Static_assert(sizeof(nl_type_10) == 40 && _Alignof(nl_type_10) == 8 && _Alignof(max_align_t) >= 8, "grant layout");
        const uintptr_t nl_grant_32 = (uintptr_t)nl_allocate_one(sizeof(nl_type_10));
        if (!nl_grant_32) {
            uintptr_t nl_loan_result_3;
            {
                nl_loan_result_3 = nl_local_8;
            }
            const uintptr_t nl_local_10 = nl_loan_result_3;
            (void)nl_local_10;
            const uintptr_t nl_local_11 = nl_local_10;
            (void)nl_local_11;
            nl_release_one((void *)nl_local_5);
        } else {
            const nl_grant_bundle nl_local_9 = {nl_grant_32, nl_grant_32};
            (void)nl_local_9;
            const nl_grant_bundle nl_pattern_4 = nl_local_9;
            const uintptr_t nl_local_10 = nl_pattern_4.f0;
            (void)nl_local_10;
            const uintptr_t nl_local_11 = nl_pattern_4.f1;
            (void)nl_local_11;
            const uintptr_t nl_local_12 = nl_local_10;
            (void)nl_local_12;
            const uintptr_t nl_local_13 = nl_local_11;
            (void)nl_local_13;
            uintptr_t nl_loan_result_14;
            {
                nl_type_12 nl_result_19 = {.tag = 1};
                const nl_type_12 nl_member_20 = nl_result_19;
                nl_type_12 nl_result_21 = {.tag = 1};
                const nl_type_12 nl_member_22 = nl_result_21;
                const uint8_t nl_member_24 = 2;
                const nl_type_10 nl_product_18 = { .f0 = nl_member_20, .f1 = nl_member_22, .f2 = nl_member_24, };
                *(nl_type_10 *)nl_local_13 = nl_product_18;
                nl_loan_result_14 = nl_local_13;
            }
            const uintptr_t nl_local_15 = nl_loan_result_14;
            (void)nl_local_15;
            _Static_assert(sizeof(nl_type_10) == 40 && _Alignof(nl_type_10) == 8 && _Alignof(max_align_t) >= 8, "grant layout");
            const uintptr_t nl_grant_29 = (uintptr_t)nl_allocate_one(sizeof(nl_type_10));
            if (!nl_grant_29) {
                uintptr_t nl_loan_result_3;
                {
                    nl_loan_result_3 = nl_local_15;
                }
                const uintptr_t nl_local_17 = nl_loan_result_3;
                (void)nl_local_17;
                const uintptr_t nl_local_18 = nl_local_17;
                (void)nl_local_18;
                nl_release_one((void *)nl_local_12);
                uintptr_t nl_loan_result_18;
                {
                    nl_loan_result_18 = nl_local_8;
                }
                const uintptr_t nl_local_20 = nl_loan_result_18;
                (void)nl_local_20;
                const uintptr_t nl_local_21 = nl_local_20;
                (void)nl_local_21;
                nl_release_one((void *)nl_local_5);
            } else {
                const nl_grant_bundle nl_local_16 = {nl_grant_29, nl_grant_29};
                (void)nl_local_16;
                const nl_grant_bundle nl_pattern_4 = nl_local_16;
                const uintptr_t nl_local_17 = nl_pattern_4.f0;
                (void)nl_local_17;
                const uintptr_t nl_local_18 = nl_pattern_4.f1;
                (void)nl_local_18;
                const uintptr_t nl_local_19 = nl_local_17;
                (void)nl_local_19;
                const uintptr_t nl_local_20 = nl_local_18;
                (void)nl_local_20;
                uintptr_t nl_loan_result_14;
                {
                    nl_type_12 nl_result_19 = {.tag = 1};
                    const nl_type_12 nl_member_20 = nl_result_19;
                    nl_type_12 nl_result_21 = {.tag = 1};
                    const nl_type_12 nl_member_22 = nl_result_21;
                    const uint8_t nl_member_24 = 3;
                    const nl_type_10 nl_product_18 = { .f0 = nl_member_20, .f1 = nl_member_22, .f2 = nl_member_24, };
                    *(nl_type_10 *)nl_local_20 = nl_product_18;
                    nl_loan_result_14 = nl_local_20;
                }
                const uintptr_t nl_local_22 = nl_loan_result_14;
                (void)nl_local_22;
                {
                    const uintptr_t nl_actual_30_0 = nl_local_8;
                    nl_type_12 nl_result_32 = {.tag = 1};
                    const nl_type_12 nl_actual_30_1 = nl_result_32;
                    const uint8_t nl_actual_30_2 = 0;
                    nl_fn_10(nl_actual_30_0, nl_actual_30_1, nl_actual_30_2);
                }
                {
                    const uintptr_t nl_actual_38_0 = nl_local_22;
                    nl_type_12 nl_result_41 = {.tag = 2, .some = nl_local_8};
                    const nl_type_12 nl_actual_38_1 = nl_result_41;
                    const uint8_t nl_actual_38_2 = 0;
                    nl_fn_10(nl_actual_38_0, nl_actual_38_1, nl_actual_38_2);
                }
                {
                    const uintptr_t nl_actual_47_0 = nl_local_15;
                    nl_type_12 nl_result_50 = {.tag = 2, .some = nl_local_8};
                    const nl_type_12 nl_actual_47_1 = nl_result_50;
                    const uint8_t nl_actual_47_2 = 0;
                    nl_fn_10(nl_actual_47_0, nl_actual_47_1, nl_actual_47_2);
                }
                nl_type_12 nl_loan_result_54;
                {
                    const nl_type_10 *const nl_grant_ref_58 = (const nl_type_10 *)nl_local_8;
                    const nl_type_10 *const nl_local_39 = nl_grant_ref_58;
                    (void)nl_local_39;
                    const nl_type_12 *const nl_field_ref_62 = &(nl_local_39->f0);
                    const nl_type_12 nl_read_63 = *nl_field_ref_62;
                    nl_loan_result_54 = nl_read_63;
                }
                const nl_type_12 nl_local_40 = nl_loan_result_54;
                (void)nl_local_40;
                const nl_type_12 nl_matched_4_67 = nl_local_40;
                uint8_t nl_match_value_4_67;
                switch (nl_matched_4_67.tag) {
                case 1: {
                    nl_match_value_4_67 = 0;
                    break;
                }
                case 2: {
                    const uintptr_t nl_local_41 = nl_matched_4_67.some;
                    (void)nl_local_41;
                    uint8_t nl_loan_result_2;
                    {
                        const nl_type_10 *const nl_grant_ref_6 = (const nl_type_10 *)nl_local_41;
                        const nl_type_10 *const nl_local_43 = nl_grant_ref_6;
                        (void)nl_local_43;
                        const uint8_t *const nl_field_ref_10 = &(nl_local_43->f2);
                        const uint8_t nl_read_11 = *nl_field_ref_10;
                        nl_loan_result_2 = nl_read_11;
                    }
                    nl_match_value_4_67 = nl_loan_result_2;
                    break;
                }
                default: abort();
                }
                const uint8_t nl_local_41 = nl_match_value_4_67;
                (void)nl_local_41;
                const uint8_t nl_int_72_0 = nl_local_41;
                const uint8_t nl_int_72_1 = 2;
                const _Bool nl_binary_72 = (_Bool)((uintmax_t)nl_int_72_0 == (uintmax_t)nl_int_72_1);
                if (!(nl_binary_72)) {
                    fputs("NewLang: assertion failed\n", stderr);
                    abort();
                }
                nl_type_12 nl_loan_result_75;
                {
                    const nl_type_10 *const nl_grant_ref_79 = (const nl_type_10 *)nl_local_15;
                    const nl_type_10 *const nl_local_43 = nl_grant_ref_79;
                    (void)nl_local_43;
                    const nl_type_12 *const nl_field_ref_83 = &(nl_local_43->f0);
                    const nl_type_12 nl_read_84 = *nl_field_ref_83;
                    nl_loan_result_75 = nl_read_84;
                }
                const nl_type_12 nl_local_44 = nl_loan_result_75;
                (void)nl_local_44;
                const nl_type_12 nl_matched_4_88 = nl_local_44;
                uint8_t nl_match_value_4_88;
                switch (nl_matched_4_88.tag) {
                case 1: {
                    nl_match_value_4_88 = 0;
                    break;
                }
                case 2: {
                    const uintptr_t nl_local_45 = nl_matched_4_88.some;
                    (void)nl_local_45;
                    uint8_t nl_loan_result_2;
                    {
                        const nl_type_10 *const nl_grant_ref_6 = (const nl_type_10 *)nl_local_45;
                        const nl_type_10 *const nl_local_47 = nl_grant_ref_6;
                        (void)nl_local_47;
                        const uint8_t *const nl_field_ref_10 = &(nl_local_47->f2);
                        const uint8_t nl_read_11 = *nl_field_ref_10;
                        nl_loan_result_2 = nl_read_11;
                    }
                    nl_match_value_4_88 = nl_loan_result_2;
                    break;
                }
                default: abort();
                }
                const uint8_t nl_local_45 = nl_match_value_4_88;
                (void)nl_local_45;
                const uint8_t nl_int_93_0 = nl_local_45;
                const uint8_t nl_int_93_1 = 3;
                const _Bool nl_binary_93 = (_Bool)((uintmax_t)nl_int_93_0 == (uintmax_t)nl_int_93_1);
                if (!(nl_binary_93)) {
                    fputs("NewLang: assertion failed\n", stderr);
                    abort();
                }
                nl_type_12 nl_loan_result_96;
                {
                    const nl_type_10 *const nl_grant_ref_100 = (const nl_type_10 *)nl_local_22;
                    const nl_type_10 *const nl_local_47 = nl_grant_ref_100;
                    (void)nl_local_47;
                    const nl_type_12 *const nl_field_ref_104 = &(nl_local_47->f1);
                    const nl_type_12 nl_read_105 = *nl_field_ref_104;
                    nl_loan_result_96 = nl_read_105;
                }
                const nl_type_12 nl_local_48 = nl_loan_result_96;
                (void)nl_local_48;
                const nl_type_12 nl_matched_4_109 = nl_local_48;
                uint8_t nl_match_value_4_109;
                switch (nl_matched_4_109.tag) {
                case 1: {
                    nl_match_value_4_109 = 0;
                    break;
                }
                case 2: {
                    const uintptr_t nl_local_49 = nl_matched_4_109.some;
                    (void)nl_local_49;
                    uint8_t nl_loan_result_2;
                    {
                        const nl_type_10 *const nl_grant_ref_6 = (const nl_type_10 *)nl_local_49;
                        const nl_type_10 *const nl_local_51 = nl_grant_ref_6;
                        (void)nl_local_51;
                        const uint8_t *const nl_field_ref_10 = &(nl_local_51->f2);
                        const uint8_t nl_read_11 = *nl_field_ref_10;
                        nl_loan_result_2 = nl_read_11;
                    }
                    nl_match_value_4_109 = nl_loan_result_2;
                    break;
                }
                default: abort();
                }
                const uint8_t nl_local_49 = nl_match_value_4_109;
                (void)nl_local_49;
                const uint8_t nl_int_114_0 = nl_local_49;
                const uint8_t nl_int_114_1 = 2;
                const _Bool nl_binary_114 = (_Bool)((uintmax_t)nl_int_114_0 == (uintmax_t)nl_int_114_1);
                if (!(nl_binary_114)) {
                    fputs("NewLang: assertion failed\n", stderr);
                    abort();
                }
                nl_type_12 nl_loan_result_117;
                {
                    const nl_type_10 *const nl_grant_ref_121 = (const nl_type_10 *)nl_local_15;
                    const nl_type_10 *const nl_local_51 = nl_grant_ref_121;
                    (void)nl_local_51;
                    const nl_type_12 *const nl_field_ref_125 = &(nl_local_51->f1);
                    const nl_type_12 nl_read_126 = *nl_field_ref_125;
                    nl_loan_result_117 = nl_read_126;
                }
                const nl_type_12 nl_local_52 = nl_loan_result_117;
                (void)nl_local_52;
                const nl_type_12 nl_matched_4_130 = nl_local_52;
                uint8_t nl_match_value_4_130;
                switch (nl_matched_4_130.tag) {
                case 1: {
                    nl_match_value_4_130 = 0;
                    break;
                }
                case 2: {
                    const uintptr_t nl_local_53 = nl_matched_4_130.some;
                    (void)nl_local_53;
                    uint8_t nl_loan_result_2;
                    {
                        const nl_type_10 *const nl_grant_ref_6 = (const nl_type_10 *)nl_local_53;
                        const nl_type_10 *const nl_local_55 = nl_grant_ref_6;
                        (void)nl_local_55;
                        const uint8_t *const nl_field_ref_10 = &(nl_local_55->f2);
                        const uint8_t nl_read_11 = *nl_field_ref_10;
                        nl_loan_result_2 = nl_read_11;
                    }
                    nl_match_value_4_130 = nl_loan_result_2;
                    break;
                }
                default: abort();
                }
                const uint8_t nl_local_53 = nl_match_value_4_130;
                (void)nl_local_53;
                const uint8_t nl_int_135_0 = nl_local_53;
                const uint8_t nl_int_135_1 = 1;
                const _Bool nl_binary_135 = (_Bool)((uintmax_t)nl_int_135_0 == (uintmax_t)nl_int_135_1);
                if (!(nl_binary_135)) {
                    fputs("NewLang: assertion failed\n", stderr);
                    abort();
                }
                {
                    const uintptr_t nl_actual_140_0 = nl_local_15;
                    const uint8_t nl_actual_140_1 = 0;
                    nl_fn_12(nl_actual_140_0, nl_actual_140_1);
                }
                uintptr_t nl_loan_result_145;
                {
                    nl_loan_result_145 = nl_local_15;
                }
                const uintptr_t nl_local_62 = nl_loan_result_145;
                (void)nl_local_62;
                const uintptr_t nl_local_63 = nl_local_62;
                (void)nl_local_63;
                nl_release_one((void *)nl_local_12);
                nl_type_12 nl_loan_result_160;
                {
                    const nl_type_10 *const nl_grant_ref_164 = (const nl_type_10 *)nl_local_8;
                    const nl_type_10 *const nl_local_65 = nl_grant_ref_164;
                    (void)nl_local_65;
                    const nl_type_12 *const nl_field_ref_168 = &(nl_local_65->f0);
                    const nl_type_12 nl_read_169 = *nl_field_ref_168;
                    nl_loan_result_160 = nl_read_169;
                }
                const nl_type_12 nl_local_66 = nl_loan_result_160;
                (void)nl_local_66;
                const nl_type_12 nl_matched_4_173 = nl_local_66;
                uint8_t nl_match_value_4_173;
                switch (nl_matched_4_173.tag) {
                case 1: {
                    nl_match_value_4_173 = 0;
                    break;
                }
                case 2: {
                    const uintptr_t nl_local_67 = nl_matched_4_173.some;
                    (void)nl_local_67;
                    uint8_t nl_loan_result_2;
                    {
                        const nl_type_10 *const nl_grant_ref_6 = (const nl_type_10 *)nl_local_67;
                        const nl_type_10 *const nl_local_69 = nl_grant_ref_6;
                        (void)nl_local_69;
                        const uint8_t *const nl_field_ref_10 = &(nl_local_69->f2);
                        const uint8_t nl_read_11 = *nl_field_ref_10;
                        nl_loan_result_2 = nl_read_11;
                    }
                    nl_match_value_4_173 = nl_loan_result_2;
                    break;
                }
                default: abort();
                }
                const uint8_t nl_local_67 = nl_match_value_4_173;
                (void)nl_local_67;
                const uint8_t nl_int_178_0 = nl_local_67;
                const uint8_t nl_int_178_1 = 3;
                const _Bool nl_binary_178 = (_Bool)((uintmax_t)nl_int_178_0 == (uintmax_t)nl_int_178_1);
                if (!(nl_binary_178)) {
                    fputs("NewLang: assertion failed\n", stderr);
                    abort();
                }
                nl_type_12 nl_loan_result_181;
                {
                    const nl_type_10 *const nl_grant_ref_185 = (const nl_type_10 *)nl_local_22;
                    const nl_type_10 *const nl_local_69 = nl_grant_ref_185;
                    (void)nl_local_69;
                    const nl_type_12 *const nl_field_ref_189 = &(nl_local_69->f1);
                    const nl_type_12 nl_read_190 = *nl_field_ref_189;
                    nl_loan_result_181 = nl_read_190;
                }
                const nl_type_12 nl_local_70 = nl_loan_result_181;
                (void)nl_local_70;
                const nl_type_12 nl_matched_4_194 = nl_local_70;
                uint8_t nl_match_value_4_194;
                switch (nl_matched_4_194.tag) {
                case 1: {
                    nl_match_value_4_194 = 0;
                    break;
                }
                case 2: {
                    const uintptr_t nl_local_71 = nl_matched_4_194.some;
                    (void)nl_local_71;
                    uint8_t nl_loan_result_2;
                    {
                        const nl_type_10 *const nl_grant_ref_6 = (const nl_type_10 *)nl_local_71;
                        const nl_type_10 *const nl_local_73 = nl_grant_ref_6;
                        (void)nl_local_73;
                        const uint8_t *const nl_field_ref_10 = &(nl_local_73->f2);
                        const uint8_t nl_read_11 = *nl_field_ref_10;
                        nl_loan_result_2 = nl_read_11;
                    }
                    nl_match_value_4_194 = nl_loan_result_2;
                    break;
                }
                default: abort();
                }
                const uint8_t nl_local_71 = nl_match_value_4_194;
                (void)nl_local_71;
                const uint8_t nl_int_199_0 = nl_local_71;
                const uint8_t nl_int_199_1 = 1;
                const _Bool nl_binary_199 = (_Bool)((uintmax_t)nl_int_199_0 == (uintmax_t)nl_int_199_1);
                if (!(nl_binary_199)) {
                    fputs("NewLang: assertion failed\n", stderr);
                    abort();
                }
                uintptr_t nl_loan_result_202;
                {
                    nl_loan_result_202 = nl_local_22;
                }
                const uintptr_t nl_local_73 = nl_loan_result_202;
                (void)nl_local_73;
                const uintptr_t nl_local_74 = nl_local_73;
                (void)nl_local_74;
                nl_release_one((void *)nl_local_19);
                uintptr_t nl_loan_result_217;
                {
                    nl_loan_result_217 = nl_local_8;
                }
                const uintptr_t nl_local_76 = nl_loan_result_217;
                (void)nl_local_76;
                const uintptr_t nl_local_77 = nl_local_76;
                (void)nl_local_77;
                nl_release_one((void *)nl_local_5);
            }
        }
    }
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
