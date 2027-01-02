/* Generated from P03-a.nl. Change that file, not this one.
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
typedef struct { uint8_t tag; union { uint32_t some; }; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 8 && _Alignof(nl_type_11) == 4 && offsetof(nl_type_11, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_11, some) == 4 && sizeof(uint32_t) == 4 && _Alignof(uint32_t) == 4, "NewLang payload target layout");
static uint32_t nl_fn_10(const _Bool nl_local_2);

static uint32_t nl_fn_10(const _Bool nl_local_2)
{
    (void)nl_local_2;
    const uint32_t nl_local_3 = ((uint32_t)UINTMAX_C(57));
    (void)nl_local_3;
    uintptr_t nl_loan_result_5;
    {
        const uint32_t *const nl_local_4 = &nl_local_3;
        (void)nl_local_4;
        nl_loan_result_5 = (uintptr_t)nl_local_4;
    }
    const uintptr_t nl_local_5 = nl_loan_result_5;
    (void)nl_local_5;
    nl_type_11 nl_if_value_1_12;
    if (nl_local_2) {
        nl_type_11 nl_result_3 = {.tag = 2, .some = ((uint32_t)UINTMAX_C(1))};
        nl_if_value_1_12 = nl_result_3;
    } else {
        nl_type_11 nl_result_2 = {.tag = 1};
        nl_if_value_1_12 = nl_result_2;
    }
    const nl_type_11 nl_local_6 = nl_if_value_1_12;
    (void)nl_local_6;
    const nl_type_11 nl_matched_1_16 = nl_local_6;
    uint32_t nl_match_value_1_16;
    switch (nl_matched_1_16.tag) {
    case 1: {
        nl_match_value_1_16 = ((uint32_t)UINTMAX_C(28));
        break;
    }
    case 2: {
        const uint32_t nl_local_7 = nl_matched_1_16.some;
        (void)nl_local_7;
        uint32_t nl_loan_result_2;
        {
            const uint32_t *const nl_local_8 = (const uint32_t *)nl_local_5;
            (void)nl_local_8;
            const uint32_t nl_read_5 = *nl_local_8;
            nl_loan_result_2 = nl_read_5;
        }
        nl_match_value_1_16 = nl_loan_result_2;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_16;
}


uint32_t r_observe(bool nl_a0)
{
    return nl_fn_10(nl_a0);
}
