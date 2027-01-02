/* Generated from P09-a.nl. Change that file, not this one.
 * newlangc 0.1.0 (P0 bootstrap), sources sha256:b5ece0e16f244cc2d0371a879b86f6c1d2898cb2afa746807e8c5f543c3c6896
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
typedef struct { uintptr_t f0; uintptr_t f1; uint8_t f2; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 24 && _Alignof(nl_type_12) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f2) == 16, "NewLang nominal field layout");
static uint32_t nl_fn_10(const _Bool nl_local_2);

static uint32_t nl_fn_10(const _Bool nl_local_2)
{
    (void)nl_local_2;
    uint32_t nl_match_value_1_3;
    _Static_assert(sizeof(uint32_t) == 4 && _Alignof(uint32_t) == 4 && _Alignof(max_align_t) >= 4, "grant layout");
    const uintptr_t nl_grant_3 = (uintptr_t)nl_allocate_one(sizeof(uint32_t));
    if (!nl_grant_3) {
        nl_match_value_1_3 = ((uint32_t)UINTMAX_C(901));
    } else {
        const nl_grant_bundle nl_local_3 = {nl_grant_3, nl_grant_3};
        (void)nl_local_3;
        const nl_grant_bundle nl_pattern_4 = nl_local_3;
        const uintptr_t nl_local_4 = nl_pattern_4.f0;
        (void)nl_local_4;
        const uintptr_t nl_local_5 = nl_pattern_4.f1;
        (void)nl_local_5;
        uint32_t nl_match_value_2_8;
        _Static_assert(sizeof(uint32_t) == 4 && _Alignof(uint32_t) == 4 && _Alignof(max_align_t) >= 4, "grant layout");
        const uintptr_t nl_grant_8 = (uintptr_t)nl_allocate_one(sizeof(uint32_t));
        if (!nl_grant_8) {
            {
                void (*volatile nl_release_one)(void *) = free;
                nl_release_one((void *)nl_local_4);
            }
            nl_match_value_2_8 = ((uint32_t)UINTMAX_C(902));
        } else {
            const nl_grant_bundle nl_local_6 = {nl_grant_8, nl_grant_8};
            (void)nl_local_6;
            const nl_grant_bundle nl_pattern_4 = nl_local_6;
            const uintptr_t nl_local_7 = nl_pattern_4.f0;
            (void)nl_local_7;
            const uintptr_t nl_local_8 = nl_pattern_4.f1;
            (void)nl_local_8;
            const uintptr_t nl_local_9 = nl_local_5;
            (void)nl_local_9;
            const uint8_t nl_local_10 = 0;
            (void)nl_local_10;
            uintptr_t nl_loan_result_14;
            {
                *(uint32_t *)nl_local_9 = ((uint32_t)UINTMAX_C(22));
                nl_loan_result_14 = nl_local_9;
            }
            const uintptr_t nl_local_12 = nl_loan_result_14;
            (void)nl_local_12;
            const uintptr_t nl_local_13 = nl_local_8;
            (void)nl_local_13;
            const uint8_t nl_local_14 = 0;
            (void)nl_local_14;
            uintptr_t nl_loan_result_29;
            {
                *(uint32_t *)nl_local_13 = ((uint32_t)UINTMAX_C(25));
                nl_loan_result_29 = nl_local_13;
            }
            const uintptr_t nl_local_16 = nl_loan_result_29;
            (void)nl_local_16;
            const uintptr_t nl_member_39 = nl_local_12;
            const uintptr_t nl_member_41 = nl_local_4;
            const uint8_t nl_member_43 = nl_local_10;
            const nl_type_12 nl_product_37 = { .f0 = nl_member_39, .f1 = nl_member_41, .f2 = nl_member_43, };
            const nl_type_12 nl_local_17 = nl_product_37;
            (void)nl_local_17;
            const uintptr_t nl_member_48 = nl_local_16;
            const uintptr_t nl_member_50 = nl_local_7;
            const uint8_t nl_member_52 = nl_local_14;
            const nl_type_12 nl_product_46 = { .f0 = nl_member_48, .f1 = nl_member_50, .f2 = nl_member_52, };
            const nl_type_12 nl_local_18 = nl_product_46;
            (void)nl_local_18;
            const nl_type_12 nl_local_19 = nl_local_17;
            (void)nl_local_19;
            uint32_t nl_if_value_3_59;
            if (nl_local_2) {
                {
                    const nl_type_12 nl_pattern_4 = nl_local_19;
                    const uintptr_t nl_local_20 = nl_pattern_4.f0;
                    (void)nl_local_20;
                    const uintptr_t nl_local_21 = nl_pattern_4.f1;
                    (void)nl_local_21;
                    const uint8_t nl_local_22 = nl_pattern_4.f2;
                    (void)nl_local_22;
                    uintptr_t nl_loan_result_8;
                    {
                        nl_loan_result_8 = nl_local_20;
                    }
                    const uintptr_t nl_local_24 = nl_loan_result_8;
                    (void)nl_local_24;
                    const uintptr_t nl_local_25 = nl_local_24;
                    (void)nl_local_25;
                    {
                        void (*volatile nl_release_one)(void *) = free;
                        nl_release_one((void *)nl_local_21);
                    }
                }
                {
                    const nl_type_12 nl_pattern_30 = nl_local_18;
                    const uintptr_t nl_local_26 = nl_pattern_30.f0;
                    (void)nl_local_26;
                    const uintptr_t nl_local_27 = nl_pattern_30.f1;
                    (void)nl_local_27;
                    const uint8_t nl_local_28 = nl_pattern_30.f2;
                    (void)nl_local_28;
                    uintptr_t nl_loan_result_34;
                    {
                        nl_loan_result_34 = nl_local_26;
                    }
                    const uintptr_t nl_local_30 = nl_loan_result_34;
                    (void)nl_local_30;
                    const uintptr_t nl_local_31 = nl_local_30;
                    (void)nl_local_31;
                    {
                        void (*volatile nl_release_one)(void *) = free;
                        nl_release_one((void *)nl_local_27);
                    }
                }
                nl_if_value_3_59 = ((uint32_t)UINTMAX_C(191));
            } else {
                {
                    const nl_type_12 nl_pattern_4 = nl_local_18;
                    const uintptr_t nl_local_20 = nl_pattern_4.f0;
                    (void)nl_local_20;
                    const uintptr_t nl_local_21 = nl_pattern_4.f1;
                    (void)nl_local_21;
                    const uint8_t nl_local_22 = nl_pattern_4.f2;
                    (void)nl_local_22;
                    uintptr_t nl_loan_result_8;
                    {
                        nl_loan_result_8 = nl_local_20;
                    }
                    const uintptr_t nl_local_24 = nl_loan_result_8;
                    (void)nl_local_24;
                    const uintptr_t nl_local_25 = nl_local_24;
                    (void)nl_local_25;
                    {
                        void (*volatile nl_release_one)(void *) = free;
                        nl_release_one((void *)nl_local_21);
                    }
                }
                {
                    const nl_type_12 nl_pattern_30 = nl_local_19;
                    const uintptr_t nl_local_26 = nl_pattern_30.f0;
                    (void)nl_local_26;
                    const uintptr_t nl_local_27 = nl_pattern_30.f1;
                    (void)nl_local_27;
                    const uint8_t nl_local_28 = nl_pattern_30.f2;
                    (void)nl_local_28;
                    uintptr_t nl_loan_result_34;
                    {
                        nl_loan_result_34 = nl_local_26;
                    }
                    const uintptr_t nl_local_30 = nl_loan_result_34;
                    (void)nl_local_30;
                    const uintptr_t nl_local_31 = nl_local_30;
                    (void)nl_local_31;
                    {
                        void (*volatile nl_release_one)(void *) = free;
                        nl_release_one((void *)nl_local_27);
                    }
                }
                nl_if_value_3_59 = ((uint32_t)UINTMAX_C(193));
            }
            nl_match_value_2_8 = nl_if_value_3_59;
        }
        nl_match_value_1_3 = nl_match_value_2_8;
    }
    return nl_match_value_1_3;
}


uint32_t r_observe(bool nl_a0)
{
    return nl_fn_10(nl_a0);
}
