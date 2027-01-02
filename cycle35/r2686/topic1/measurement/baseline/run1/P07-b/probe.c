/* Generated from P07-b.nl. Change that file, not this one.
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
typedef struct { uint8_t tag; union { uintptr_t some; }; } nl_type_13;
_Static_assert(sizeof(nl_type_13) == 16 && _Alignof(nl_type_13) == 8 && offsetof(nl_type_13, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_13, some) == 8 && sizeof(uintptr_t) == 8 && _Alignof(uintptr_t) == 8, "NewLang payload target layout");
typedef struct { nl_type_13 f0; uint32_t f1; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 24 && _Alignof(nl_type_11) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 16, "NewLang nominal field layout");
static nl_type_13 nl_fn_11(const nl_type_11 *const nl_local_28);
static uint32_t nl_fn_10(const _Bool nl_local_4);
static uint32_t nl_fn_12(const _Bool nl_local_3);
static uint32_t nl_fn_13(const _Bool nl_local_2);

static nl_type_13 nl_fn_11(const nl_type_11 *const nl_local_28)
{
    (void)nl_local_28;
    const nl_type_13 *const nl_field_ref_3 = &(nl_local_28->f0);
    const nl_type_13 nl_read_4 = *nl_field_ref_3;
    return nl_read_4;
}

static uint32_t nl_fn_10(const _Bool nl_local_4)
{
    (void)nl_local_4;
    uint32_t nl_match_value_1_3;
    _Static_assert(sizeof(nl_type_11) == 24 && _Alignof(nl_type_11) == 8 && _Alignof(max_align_t) >= 8, "grant layout");
    const uintptr_t nl_grant_3 = (uintptr_t)nl_allocate_one(sizeof(nl_type_11));
    if (!nl_grant_3) {
        nl_match_value_1_3 = ((uint32_t)UINTMAX_C(701));
    } else {
        const nl_grant_bundle nl_local_5 = {nl_grant_3, nl_grant_3};
        (void)nl_local_5;
        const nl_grant_bundle nl_pattern_4 = nl_local_5;
        const uintptr_t nl_local_6 = nl_pattern_4.f0;
        (void)nl_local_6;
        const uintptr_t nl_local_7 = nl_pattern_4.f1;
        (void)nl_local_7;
        uint32_t nl_match_value_2_8;
        _Static_assert(sizeof(nl_type_11) == 24 && _Alignof(nl_type_11) == 8 && _Alignof(max_align_t) >= 8, "grant layout");
        const uintptr_t nl_grant_8 = (uintptr_t)nl_allocate_one(sizeof(nl_type_11));
        if (!nl_grant_8) {
            {
                void (*volatile nl_release_one)(void *) = free;
                nl_release_one((void *)nl_local_6);
            }
            nl_match_value_2_8 = ((uint32_t)UINTMAX_C(702));
        } else {
            const nl_grant_bundle nl_local_8 = {nl_grant_8, nl_grant_8};
            (void)nl_local_8;
            const nl_grant_bundle nl_pattern_4 = nl_local_8;
            const uintptr_t nl_local_9 = nl_pattern_4.f0;
            (void)nl_local_9;
            const uintptr_t nl_local_10 = nl_pattern_4.f1;
            (void)nl_local_10;
            uint32_t nl_match_value_3_8;
            _Static_assert(sizeof(nl_type_11) == 24 && _Alignof(nl_type_11) == 8 && _Alignof(max_align_t) >= 8, "grant layout");
            const uintptr_t nl_grant_8 = (uintptr_t)nl_allocate_one(sizeof(nl_type_11));
            if (!nl_grant_8) {
                {
                    void (*volatile nl_release_one)(void *) = free;
                    nl_release_one((void *)nl_local_9);
                }
                {
                    void (*volatile nl_release_one)(void *) = free;
                    nl_release_one((void *)nl_local_6);
                }
                nl_match_value_3_8 = ((uint32_t)UINTMAX_C(703));
            } else {
                const nl_grant_bundle nl_local_11 = {nl_grant_8, nl_grant_8};
                (void)nl_local_11;
                const nl_grant_bundle nl_pattern_4 = nl_local_11;
                const uintptr_t nl_local_12 = nl_pattern_4.f0;
                (void)nl_local_12;
                const uintptr_t nl_local_13 = nl_pattern_4.f1;
                (void)nl_local_13;
                const uintptr_t nl_local_14 = nl_local_13;
                (void)nl_local_14;
                const uint8_t nl_local_15 = 0;
                (void)nl_local_15;
                uintptr_t nl_loan_result_14;
                {
                    nl_type_13 nl_result_19 = {.tag = 1};
                    const nl_type_13 nl_member_20 = nl_result_19;
                    uint32_t nl_if_value_5_22;
                    if (nl_local_4) {
                        nl_if_value_5_22 = ((uint32_t)UINTMAX_C(219));
                    } else {
                        nl_if_value_5_22 = ((uint32_t)UINTMAX_C(212));
                    }
                    const uint32_t nl_member_23 = nl_if_value_5_22;
                    const nl_type_11 nl_product_18 = { .f0 = nl_member_20, .f1 = nl_member_23, };
                    *(nl_type_11 *)nl_local_14 = nl_product_18;
                    nl_loan_result_14 = nl_local_14;
                }
                const uintptr_t nl_local_17 = nl_loan_result_14;
                (void)nl_local_17;
                const uintptr_t nl_local_18 = nl_local_10;
                (void)nl_local_18;
                const uint8_t nl_local_19 = 0;
                (void)nl_local_19;
                uintptr_t nl_loan_result_34;
                {
                    nl_type_13 nl_result_40 = {.tag = 2, .some = nl_local_17};
                    const nl_type_13 nl_member_41 = nl_result_40;
                    const uint32_t nl_member_43 = ((uint32_t)UINTMAX_C(143));
                    const nl_type_11 nl_product_38 = { .f0 = nl_member_41, .f1 = nl_member_43, };
                    *(nl_type_11 *)nl_local_18 = nl_product_38;
                    nl_loan_result_34 = nl_local_18;
                }
                const uintptr_t nl_local_21 = nl_loan_result_34;
                (void)nl_local_21;
                const uintptr_t nl_local_22 = nl_local_7;
                (void)nl_local_22;
                const uint8_t nl_local_23 = 0;
                (void)nl_local_23;
                uintptr_t nl_loan_result_54;
                {
                    nl_type_13 nl_result_60 = {.tag = 2, .some = nl_local_21};
                    const nl_type_13 nl_member_61 = nl_result_60;
                    const uint32_t nl_member_63 = ((uint32_t)UINTMAX_C(127));
                    const nl_type_11 nl_product_58 = { .f0 = nl_member_61, .f1 = nl_member_63, };
                    *(nl_type_11 *)nl_local_22 = nl_product_58;
                    nl_loan_result_54 = nl_local_22;
                }
                const uintptr_t nl_local_25 = nl_loan_result_54;
                (void)nl_local_25;
                nl_type_13 nl_loan_result_67;
                {
                    const nl_type_11 *const nl_grant_ref_71 = (const nl_type_11 *)nl_local_25;
                    const nl_type_11 *const nl_local_27 = nl_grant_ref_71;
                    (void)nl_local_27;
                    const nl_type_11 *const nl_actual_74_0 = nl_local_27;
                    const nl_type_13 nl_call_74 = nl_fn_11(nl_actual_74_0);
                    nl_loan_result_67 = nl_call_74;
                }
                const nl_type_13 nl_matched_4_76 = nl_loan_result_67;
                uint32_t nl_match_value_4_76;
                switch (nl_matched_4_76.tag) {
                case 1: {
                    nl_match_value_4_76 = ((uint32_t)UINTMAX_C(107));
                    break;
                }
                case 2: {
                    const uintptr_t nl_local_29 = nl_matched_4_76.some;
                    (void)nl_local_29;
                    nl_type_13 nl_loan_result_2;
                    {
                        const nl_type_11 *const nl_grant_ref_6 = (const nl_type_11 *)nl_local_29;
                        const nl_type_11 *const nl_local_31 = nl_grant_ref_6;
                        (void)nl_local_31;
                        const nl_type_11 *const nl_actual_9_0 = nl_local_31;
                        const nl_type_13 nl_call_9 = nl_fn_11(nl_actual_9_0);
                        nl_loan_result_2 = nl_call_9;
                    }
                    const nl_type_13 nl_matched_5_11 = nl_loan_result_2;
                    uint32_t nl_match_value_5_11;
                    switch (nl_matched_5_11.tag) {
                    case 1: {
                        nl_match_value_5_11 = ((uint32_t)UINTMAX_C(117));
                        break;
                    }
                    case 2: {
                        const uintptr_t nl_local_33 = nl_matched_5_11.some;
                        (void)nl_local_33;
                        uint32_t nl_loan_result_2;
                        {
                            const nl_type_11 *const nl_grant_ref_6 = (const nl_type_11 *)nl_local_33;
                            const nl_type_11 *const nl_local_35 = nl_grant_ref_6;
                            (void)nl_local_35;
                            const uint32_t *const nl_field_ref_10 = &(nl_local_35->f1);
                            const uint32_t nl_read_11 = *nl_field_ref_10;
                            nl_loan_result_2 = nl_read_11;
                        }
                        nl_match_value_5_11 = nl_loan_result_2;
                        break;
                    }
                    default: abort();
                    }
                    nl_match_value_4_76 = nl_match_value_5_11;
                    break;
                }
                default: abort();
                }
                const uint32_t nl_local_29 = nl_match_value_4_76;
                (void)nl_local_29;
                {
                    uintptr_t nl_loan_result_80;
                    {
                        nl_loan_result_80 = nl_local_21;
                    }
                    const uintptr_t nl_local_31 = nl_loan_result_80;
                    (void)nl_local_31;
                    const uintptr_t nl_local_32 = nl_local_31;
                    (void)nl_local_32;
                    {
                        void (*volatile nl_release_one)(void *) = free;
                        nl_release_one((void *)nl_local_9);
                    }
                }
                {
                    uintptr_t nl_loan_result_101;
                    {
                        nl_loan_result_101 = nl_local_17;
                    }
                    const uintptr_t nl_local_34 = nl_loan_result_101;
                    (void)nl_local_34;
                    const uintptr_t nl_local_35 = nl_local_34;
                    (void)nl_local_35;
                    {
                        void (*volatile nl_release_one)(void *) = free;
                        nl_release_one((void *)nl_local_12);
                    }
                }
                {
                    uintptr_t nl_loan_result_122;
                    {
                        nl_loan_result_122 = nl_local_25;
                    }
                    const uintptr_t nl_local_37 = nl_loan_result_122;
                    (void)nl_local_37;
                    const uintptr_t nl_local_38 = nl_local_37;
                    (void)nl_local_38;
                    {
                        void (*volatile nl_release_one)(void *) = free;
                        nl_release_one((void *)nl_local_6);
                    }
                }
                nl_match_value_3_8 = nl_local_29;
            }
            nl_match_value_2_8 = nl_match_value_3_8;
        }
        nl_match_value_1_3 = nl_match_value_2_8;
    }
    return nl_match_value_1_3;
}

static uint32_t nl_fn_12(const _Bool nl_local_3)
{
    (void)nl_local_3;
    const _Bool nl_actual_2_0 = nl_local_3;
    const uint32_t nl_call_2 = nl_fn_10(nl_actual_2_0);
    return nl_call_2;
}

static uint32_t nl_fn_13(const _Bool nl_local_2)
{
    (void)nl_local_2;
    const _Bool nl_actual_2_0 = nl_local_2;
    const uint32_t nl_call_2 = nl_fn_12(nl_actual_2_0);
    return nl_call_2;
}


uint32_t r_observe(bool nl_a0)
{
    return nl_fn_13(nl_a0);
}
