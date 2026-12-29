/* Generated from 2611-loop-export.nl. Change that file, not this one.
 * newlangc 0.1.0 (P0 bootstrap), sources sha256:cfe308d900ffc75e3fc3e4ec4b5b4e0bd268831674f26b5c4d4e67b7f8e4dfa7
 * --emit-c-library --contracts=check */
#include "2611-lib.h"

#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_fn_10(const size_t nl_local_2);

static size_t nl_fn_10(const size_t nl_local_2)
{
    (void)nl_local_2;
    size_t nl_loop_value_4;
    size_t nl_loop_carry_4 = ((size_t)UINTMAX_C(0));
    size_t nl_loop_carry_4_1 = ((size_t)UINTMAX_C(1));
    for (;;) {
        const size_t nl_local_3 = nl_loop_carry_4;
        (void)nl_local_3;
        const size_t nl_local_4 = nl_loop_carry_4_1;
        (void)nl_local_4;
        const _Bool nl_binary_4 = nl_local_3 == ((size_t)UINTMAX_C(0));
        if (nl_binary_4) {
            nl_loop_value_4 = nl_local_4;
            break;
        } else {
        }
        const size_t nl_int_11_0 = nl_local_3;
        const size_t nl_int_11_1 = nl_local_2;
        const _Bool nl_division_invalid_11 = nl_int_11_1 == 0;
        const size_t nl_binary_11 = nl_division_invalid_11 ? (abort(), 0) : (size_t)((uintmax_t)nl_int_11_0 / (uintmax_t)(nl_division_invalid_11 ? 1 : nl_int_11_1));
        const size_t nl_loop_next_15_0 = nl_binary_11;
        const size_t nl_int_14_0 = nl_local_4;
        const size_t nl_int_14_1 = ((size_t)UINTMAX_C(1));
        const size_t nl_binary_14 = (size_t)((uintmax_t)nl_int_14_0 + (uintmax_t)nl_int_14_1);
        const size_t nl_loop_next_15_1 = nl_binary_14;
        nl_loop_carry_4 = nl_loop_next_15_0;
        nl_loop_carry_4_1 = nl_loop_next_15_1;
        continue;
    }
    return nl_loop_value_4;
}


size_t h1(size_t nl_a0)
{
    return nl_fn_10(nl_a0);
}
