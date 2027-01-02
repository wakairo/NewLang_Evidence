/* Generated from P01-a.nl. Change that file, not this one.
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
static uint32_t nl_fn_10(const _Bool nl_local_2);

static uint32_t nl_fn_10(const _Bool nl_local_2)
{
    (void)nl_local_2;
    uint32_t nl_if_value_1_3;
    if (nl_local_2) {
        nl_if_value_1_3 = ((uint32_t)UINTMAX_C(83));
    } else {
        nl_if_value_1_3 = ((uint32_t)UINTMAX_C(19));
    }
    const uint32_t nl_local_3 = nl_if_value_1_3;
    (void)nl_local_3;
    uintptr_t nl_loan_result_6;
    {
        const uint32_t *const nl_local_4 = &nl_local_3;
        (void)nl_local_4;
        nl_loan_result_6 = (uintptr_t)nl_local_4;
    }
    const uintptr_t nl_local_5 = nl_loan_result_6;
    (void)nl_local_5;
    uint32_t nl_loan_result_12;
    {
        const uint32_t *const nl_local_6 = (const uint32_t *)nl_local_5;
        (void)nl_local_6;
        const uint32_t nl_read_15 = *nl_local_6;
        nl_loan_result_12 = nl_read_15;
    }
    return nl_loan_result_12;
}


uint32_t r_observe(bool nl_a0)
{
    return nl_fn_10(nl_a0);
}
