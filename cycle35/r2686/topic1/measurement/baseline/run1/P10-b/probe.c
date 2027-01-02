/* Generated from P10-b.nl. Change that file, not this one.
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
typedef struct { uintptr_t f0; uintptr_t f1; uint8_t f2; } nl_type_13;
_Static_assert(sizeof(nl_type_13) == 24 && _Alignof(nl_type_13) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_13, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_13, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_13, f2) == 16, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { uint32_t some; }; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 8 && _Alignof(nl_type_11) == 4 && offsetof(nl_type_11, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_11, some) == 4 && sizeof(uint32_t) == 4 && _Alignof(uint32_t) == 4, "NewLang payload target layout");
static nl_type_13 nl_fn_10(const nl_type_13 nl_local_13);
static uint32_t nl_fn_11(const _Bool nl_local_2);

static nl_type_13 nl_fn_10(const nl_type_13 nl_local_13)
{
    (void)nl_local_13;
    return nl_local_13;
}

static uint32_t nl_fn_11(const _Bool nl_local_2)
{
    (void)nl_local_2;
    uint32_t nl_match_value_1_3;
    _Static_assert(sizeof(uint32_t) == 4 && _Alignof(uint32_t) == 4 && _Alignof(max_align_t) >= 4, "grant layout");
    const uintptr_t nl_grant_3 = (uintptr_t)nl_allocate_one(sizeof(uint32_t));
    if (!nl_grant_3) {
        nl_match_value_1_3 = ((uint32_t)UINTMAX_C(1001));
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
            *(uint32_t *)nl_local_6 = ((uint32_t)UINTMAX_C(232));
            nl_loan_result_14 = nl_local_6;
        }
        const uintptr_t nl_local_9 = nl_loan_result_14;
        (void)nl_local_9;
        const uintptr_t nl_member_24 = nl_local_9;
        const uintptr_t nl_member_26 = nl_local_4;
        const uint8_t nl_member_28 = nl_local_7;
        const nl_type_13 nl_product_22 = { .f0 = nl_member_24, .f1 = nl_member_26, .f2 = nl_member_28, };
        const nl_type_13 nl_local_10 = nl_product_22;
        (void)nl_local_10;
        nl_type_11 nl_if_value_2_32;
        if (nl_local_2) {
            nl_type_11 nl_result_3 = {.tag = 2, .some = ((uint32_t)UINTMAX_C(69))};
            nl_if_value_2_32 = nl_result_3;
        } else {
            nl_type_11 nl_result_2 = {.tag = 1};
            nl_if_value_2_32 = nl_result_2;
        }
        const nl_type_11 nl_local_11 = nl_if_value_2_32;
        (void)nl_local_11;
        const nl_type_11 nl_matched_2_36 = nl_local_11;
        nl_type_13 nl_match_value_2_36;
        switch (nl_matched_2_36.tag) {
        case 1: {
            nl_match_value_2_36 = nl_local_10;
            break;
        }
        case 2: {
            const uint32_t nl_local_12 = nl_matched_2_36.some;
            (void)nl_local_12;
            const nl_type_13 nl_actual_2_0 = nl_local_10;
            const nl_type_13 nl_call_2 = nl_fn_10(nl_actual_2_0);
            nl_match_value_2_36 = nl_call_2;
            break;
        }
        default: abort();
        }
        const nl_type_13 nl_local_12 = nl_match_value_2_36;
        (void)nl_local_12;
        {
            const nl_type_13 nl_pattern_42 = nl_local_12;
            const uintptr_t nl_local_13 = nl_pattern_42.f0;
            (void)nl_local_13;
            const uintptr_t nl_local_14 = nl_pattern_42.f1;
            (void)nl_local_14;
            const uint8_t nl_local_15 = nl_pattern_42.f2;
            (void)nl_local_15;
            uintptr_t nl_loan_result_46;
            {
                nl_loan_result_46 = nl_local_13;
            }
            const uintptr_t nl_local_17 = nl_loan_result_46;
            (void)nl_local_17;
            const uintptr_t nl_local_18 = nl_local_17;
            (void)nl_local_18;
            {
                void (*volatile nl_release_one)(void *) = free;
                nl_release_one((void *)nl_local_14);
            }
        }
        uint32_t nl_if_value_2_67;
        if (nl_local_2) {
            nl_if_value_2_67 = ((uint32_t)UINTMAX_C(211));
        } else {
            nl_if_value_2_67 = ((uint32_t)UINTMAX_C(209));
        }
        nl_match_value_1_3 = nl_if_value_2_67;
    }
    return nl_match_value_1_3;
}


uint32_t r_observe(bool nl_a0)
{
    return nl_fn_11(nl_a0);
}
