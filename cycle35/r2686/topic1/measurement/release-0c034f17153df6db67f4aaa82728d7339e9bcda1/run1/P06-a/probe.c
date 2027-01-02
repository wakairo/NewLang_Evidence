/* Generated from P06-a.nl. Change that file, not this one.
 * newlangc 0.1.0 (P0 bootstrap), sources sha256:4526a0aaf9cb928e397f30f44fb81abc5215f9186c8ccb827bbe50fd29bb1aec
 * --emit-c-library --contracts=check */
#include "probe.h"

#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdlib.h>
#include <stddef.h>
typedef struct { uintptr_t f0, f1; } nl_grant_bundle;
/* Preserve actual allocator outcomes through host optimization. */
static void *(*volatile nl_allocate_one)(size_t) = malloc;
typedef struct { uint8_t tag; union { uintptr_t some; }; } nl_type_13;
_Static_assert(sizeof(nl_type_13) == 16 && _Alignof(nl_type_13) == 8 && offsetof(nl_type_13, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_13, some) == 8 && sizeof(uintptr_t) == 8 && _Alignof(uintptr_t) == 8, "NewLang payload target layout");
typedef struct { nl_type_13 f0; uint32_t f1; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 24 && _Alignof(nl_type_11) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 16, "NewLang nominal field layout");
static uint32_t nl_fn_10(const _Bool nl_local_2);

static uint32_t nl_fn_10(const _Bool nl_local_2)
{
    (void)nl_local_2;
    uint32_t nl_match_value_1_3;
    _Static_assert(sizeof(nl_type_11) == 24 && _Alignof(nl_type_11) == 8 && _Alignof(max_align_t) >= 8, "grant layout");
    const uintptr_t nl_grant_3 = (uintptr_t)nl_allocate_one(sizeof(nl_type_11));
    if (!nl_grant_3) {
        nl_match_value_1_3 = ((uint32_t)UINTMAX_C(601));
    } else {
        const nl_grant_bundle nl_local_3 = {nl_grant_3, nl_grant_3};
        (void)nl_local_3;
        const nl_grant_bundle nl_pattern_4 = nl_local_3;
        const uintptr_t nl_local_4 = nl_pattern_4.f0;
        (void)nl_local_4;
        const uintptr_t nl_local_5 = nl_pattern_4.f1;
        (void)nl_local_5;
        uint32_t nl_match_value_2_8;
        _Static_assert(sizeof(nl_type_11) == 24 && _Alignof(nl_type_11) == 8 && _Alignof(max_align_t) >= 8, "grant layout");
        const uintptr_t nl_grant_8 = (uintptr_t)nl_allocate_one(sizeof(nl_type_11));
        if (!nl_grant_8) {
            {
                void (*volatile nl_release_one)(void *) = free;
                nl_release_one((void *)nl_local_4);
            }
            nl_match_value_2_8 = ((uint32_t)UINTMAX_C(602));
        } else {
            const nl_grant_bundle nl_local_6 = {nl_grant_8, nl_grant_8};
            (void)nl_local_6;
            const nl_grant_bundle nl_pattern_4 = nl_local_6;
            const uintptr_t nl_local_7 = nl_pattern_4.f0;
            (void)nl_local_7;
            const uintptr_t nl_local_8 = nl_pattern_4.f1;
            (void)nl_local_8;
            const uintptr_t nl_local_9 = nl_local_8;
            (void)nl_local_9;
            const uint8_t nl_local_10 = 0;
            (void)nl_local_10;
            uintptr_t nl_loan_result_14;
            {
                nl_type_13 nl_result_19 = {.tag = 1};
                const nl_type_13 nl_member_20 = nl_result_19;
                const uint32_t nl_member_22 = ((uint32_t)UINTMAX_C(103));
                const nl_type_11 nl_product_18 = { .f0 = nl_member_20, .f1 = nl_member_22, };
                *(nl_type_11 *)nl_local_9 = nl_product_18;
                nl_loan_result_14 = nl_local_9;
            }
            const uintptr_t nl_local_12 = nl_loan_result_14;
            (void)nl_local_12;
            const uintptr_t nl_local_13 = nl_local_5;
            (void)nl_local_13;
            const uint8_t nl_local_14 = 0;
            (void)nl_local_14;
            uintptr_t nl_loan_result_33;
            {
                nl_type_13 nl_result_39 = {.tag = 2, .some = nl_local_12};
                const nl_type_13 nl_member_40 = nl_result_39;
                const uint32_t nl_member_42 = ((uint32_t)UINTMAX_C(97));
                const nl_type_11 nl_product_37 = { .f0 = nl_member_40, .f1 = nl_member_42, };
                *(nl_type_11 *)nl_local_13 = nl_product_37;
                nl_loan_result_33 = nl_local_13;
            }
            const uintptr_t nl_local_16 = nl_loan_result_33;
            (void)nl_local_16;
            nl_type_13 nl_loan_result_46;
            {
                const nl_type_11 *const nl_grant_ref_50 = (const nl_type_11 *)nl_local_16;
                const nl_type_11 *const nl_local_18 = nl_grant_ref_50;
                (void)nl_local_18;
                const nl_type_13 *const nl_field_ref_54 = &(nl_local_18->f0);
                const nl_type_13 nl_read_55 = *nl_field_ref_54;
                nl_loan_result_46 = nl_read_55;
            }
            const nl_type_13 nl_matched_3_56 = nl_loan_result_46;
            uint32_t nl_match_value_3_56;
            switch (nl_matched_3_56.tag) {
            case 1: {
                nl_match_value_3_56 = ((uint32_t)UINTMAX_C(106));
                break;
            }
            case 2: {
                const uintptr_t nl_local_19 = nl_matched_3_56.some;
                (void)nl_local_19;
                uint32_t nl_loan_result_2;
                {
                    nl_type_11 *const nl_grant_ref_6 = (nl_type_11 *)nl_local_19;
                    nl_type_11 *const nl_local_21 = nl_grant_ref_6;
                    (void)nl_local_21;
                    uint32_t *const nl_field_ref_11 = &(nl_local_21->f1);
                    uint32_t nl_if_value_5_13;
                    if (nl_local_2) {
                        nl_if_value_5_13 = ((uint32_t)UINTMAX_C(169));
                    } else {
                        nl_if_value_5_13 = ((uint32_t)UINTMAX_C(142));
                    }
                    const uint32_t nl_incoming_9 = nl_if_value_5_13;
                    const uint32_t nl_replace_old_9 = *nl_field_ref_11;
                    *nl_field_ref_11 = nl_incoming_9;
                    const uint32_t nl_local_22 = nl_replace_old_9;
                    (void)nl_local_22;
                    uint32_t *const nl_field_ref_17 = &(nl_local_21->f1);
                    const uint32_t nl_read_18 = *nl_field_ref_17;
                    nl_loan_result_2 = nl_read_18;
                }
                nl_match_value_3_56 = nl_loan_result_2;
                break;
            }
            default: abort();
            }
            const uint32_t nl_local_19 = nl_match_value_3_56;
            (void)nl_local_19;
            {
                uintptr_t nl_loan_result_60;
                {
                    nl_loan_result_60 = nl_local_16;
                }
                const uintptr_t nl_local_21 = nl_loan_result_60;
                (void)nl_local_21;
                const uintptr_t nl_local_22 = nl_local_21;
                (void)nl_local_22;
                {
                    void (*volatile nl_release_one)(void *) = free;
                    nl_release_one((void *)nl_local_4);
                }
            }
            {
                uintptr_t nl_loan_result_81;
                {
                    nl_loan_result_81 = nl_local_12;
                }
                const uintptr_t nl_local_24 = nl_loan_result_81;
                (void)nl_local_24;
                const uintptr_t nl_local_25 = nl_local_24;
                (void)nl_local_25;
                {
                    void (*volatile nl_release_one)(void *) = free;
                    nl_release_one((void *)nl_local_7);
                }
            }
            nl_match_value_2_8 = nl_local_19;
        }
        nl_match_value_1_3 = nl_match_value_2_8;
    }
    return nl_match_value_1_3;
}


uint32_t r_observe(bool nl_a0)
{
    return nl_fn_10(nl_a0);
}
