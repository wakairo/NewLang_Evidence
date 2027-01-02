/* Generated from P12-b.nl. Change that file, not this one.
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
static nl_grant_bundle nl_fn_10(const nl_grant_bundle nl_local_5, const nl_grant_bundle nl_local_6, const _Bool nl_local_7);
static uint32_t nl_fn_11(const _Bool nl_local_2);

static nl_grant_bundle nl_fn_10(const nl_grant_bundle nl_local_5, const nl_grant_bundle nl_local_6, const _Bool nl_local_7)
{
    (void)nl_local_5;
    (void)nl_local_6;
    (void)nl_local_7;
    nl_grant_bundle nl_if_value_1_3;
    if (nl_local_7) {
        {
            const nl_grant_bundle nl_pattern_4 = nl_local_6;
            const uintptr_t nl_local_8 = nl_pattern_4.f0;
            (void)nl_local_8;
            const uintptr_t nl_local_9 = nl_pattern_4.f1;
            (void)nl_local_9;
            {
                void (*volatile nl_release_one)(void *) = free;
                nl_release_one((void *)nl_local_8);
            }
        }
        nl_if_value_1_3 = nl_local_5;
    } else {
        {
            const nl_grant_bundle nl_pattern_4 = nl_local_5;
            const uintptr_t nl_local_8 = nl_pattern_4.f0;
            (void)nl_local_8;
            const uintptr_t nl_local_9 = nl_pattern_4.f1;
            (void)nl_local_9;
            {
                void (*volatile nl_release_one)(void *) = free;
                nl_release_one((void *)nl_local_8);
            }
        }
        nl_if_value_1_3 = nl_local_6;
    }
    return nl_if_value_1_3;
}

static uint32_t nl_fn_11(const _Bool nl_local_2)
{
    (void)nl_local_2;
    uint32_t nl_match_value_1_3;
    _Static_assert(sizeof(uint32_t) == 4 && _Alignof(uint32_t) == 4 && _Alignof(max_align_t) >= 4, "grant layout");
    const uintptr_t nl_grant_3 = (uintptr_t)nl_allocate_one(sizeof(uint32_t));
    if (!nl_grant_3) {
        nl_match_value_1_3 = ((uint32_t)UINTMAX_C(1201));
    } else {
        const nl_grant_bundle nl_local_3 = {nl_grant_3, nl_grant_3};
        (void)nl_local_3;
        uint32_t nl_match_value_2_4;
        _Static_assert(sizeof(uint32_t) == 4 && _Alignof(uint32_t) == 4 && _Alignof(max_align_t) >= 4, "grant layout");
        const uintptr_t nl_grant_4 = (uintptr_t)nl_allocate_one(sizeof(uint32_t));
        if (!nl_grant_4) {
            {
                const nl_grant_bundle nl_pattern_5 = nl_local_3;
                const uintptr_t nl_local_4 = nl_pattern_5.f0;
                (void)nl_local_4;
                const uintptr_t nl_local_5 = nl_pattern_5.f1;
                (void)nl_local_5;
                {
                    void (*volatile nl_release_one)(void *) = free;
                    nl_release_one((void *)nl_local_4);
                }
            }
            nl_match_value_2_4 = ((uint32_t)UINTMAX_C(1202));
        } else {
            const nl_grant_bundle nl_local_4 = {nl_grant_4, nl_grant_4};
            (void)nl_local_4;
            const nl_grant_bundle nl_actual_3_0 = nl_local_3;
            const nl_grant_bundle nl_actual_3_1 = nl_local_4;
            const _Bool nl_actual_3_2 = nl_local_2;
            const nl_grant_bundle nl_call_3 = nl_fn_10(nl_actual_3_0, nl_actual_3_1, nl_actual_3_2);
            const nl_grant_bundle nl_local_8 = nl_call_3;
            (void)nl_local_8;
            {
                const nl_grant_bundle nl_pattern_11 = nl_local_8;
                const uintptr_t nl_local_9 = nl_pattern_11.f0;
                (void)nl_local_9;
                const uintptr_t nl_local_10 = nl_pattern_11.f1;
                (void)nl_local_10;
                {
                    void (*volatile nl_release_one)(void *) = free;
                    nl_release_one((void *)nl_local_9);
                }
            }
            uint32_t nl_if_value_3_21;
            if (nl_local_2) {
                nl_if_value_3_21 = ((uint32_t)UINTMAX_C(283));
            } else {
                nl_if_value_3_21 = ((uint32_t)UINTMAX_C(281));
            }
            nl_match_value_2_4 = nl_if_value_3_21;
        }
        nl_match_value_1_3 = nl_match_value_2_4;
    }
    return nl_match_value_1_3;
}


uint32_t r_observe(bool nl_a0)
{
    return nl_fn_11(nl_a0);
}
