/* Generated from P11-b.nl. Change that file, not this one.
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
static void nl_fn_10(const nl_type_12 nl_local_14);
static uint32_t nl_fn_11(const _Bool nl_local_2);

static void nl_fn_10(const nl_type_12 nl_local_14)
{
    (void)nl_local_14;
    const nl_type_12 nl_pattern_3 = nl_local_14;
    const uintptr_t nl_local_15 = nl_pattern_3.f0;
    (void)nl_local_15;
    const uintptr_t nl_local_16 = nl_pattern_3.f1;
    (void)nl_local_16;
    const uint8_t nl_local_17 = nl_pattern_3.f2;
    (void)nl_local_17;
    uintptr_t nl_loan_result_7;
    {
        nl_loan_result_7 = nl_local_15;
    }
    const uintptr_t nl_local_19 = nl_loan_result_7;
    (void)nl_local_19;
    const uintptr_t nl_local_20 = nl_local_19;
    (void)nl_local_20;
    {
        void (*volatile nl_release_one)(void *) = free;
        nl_release_one((void *)nl_local_16);
    }
    return;
}

static uint32_t nl_fn_11(const _Bool nl_local_2)
{
    (void)nl_local_2;
    uint32_t nl_match_value_1_3;
    _Static_assert(sizeof(uint32_t) == 4 && _Alignof(uint32_t) == 4 && _Alignof(max_align_t) >= 4, "grant layout");
    const uintptr_t nl_grant_3 = (uintptr_t)nl_allocate_one(sizeof(uint32_t));
    if (!nl_grant_3) {
        nl_match_value_1_3 = ((uint32_t)UINTMAX_C(1101));
    } else {
        const nl_grant_bundle nl_local_3 = {nl_grant_3, nl_grant_3};
        (void)nl_local_3;
        const nl_grant_bundle nl_pattern_4 = nl_local_3;
        const uintptr_t nl_local_4 = nl_pattern_4.f0;
        (void)nl_local_4;
        const uintptr_t nl_local_5 = nl_pattern_4.f1;
        (void)nl_local_5;
        const uintptr_t nl_local_6 = nl_local_5;
        (void)nl_local_6;
        const uint8_t nl_local_7 = 0;
        (void)nl_local_7;
        uintptr_t nl_loan_result_14;
        {
            uint32_t nl_if_value_3_19;
            if (nl_local_2) {
                nl_if_value_3_19 = ((uint32_t)UINTMAX_C(273));
            } else {
                nl_if_value_3_19 = ((uint32_t)UINTMAX_C(245));
            }
            *(uint32_t *)nl_local_6 = nl_if_value_3_19;
            nl_loan_result_14 = nl_local_6;
        }
        const uintptr_t nl_local_9 = nl_loan_result_14;
        (void)nl_local_9;
        uint32_t nl_loan_result_23;
        {
            const uint32_t *const nl_grant_ref_27 = (const uint32_t *)nl_local_9;
            const uint32_t *const nl_local_11 = nl_grant_ref_27;
            (void)nl_local_11;
            const uint32_t nl_read_31 = *nl_local_11;
            nl_loan_result_23 = nl_read_31;
        }
        const uint32_t nl_local_12 = nl_loan_result_23;
        (void)nl_local_12;
        const uintptr_t nl_member_36 = nl_local_9;
        const uintptr_t nl_member_38 = nl_local_4;
        const uint8_t nl_member_40 = nl_local_7;
        const nl_type_12 nl_product_34 = { .f0 = nl_member_36, .f1 = nl_member_38, .f2 = nl_member_40, };
        const nl_type_12 nl_local_13 = nl_product_34;
        (void)nl_local_13;
        const nl_type_12 nl_actual_43_0 = nl_local_13;
        nl_fn_10(nl_actual_43_0);
        nl_match_value_1_3 = nl_local_12;
    }
    return nl_match_value_1_3;
}


uint32_t r_observe(bool nl_a0)
{
    return nl_fn_11(nl_a0);
}
