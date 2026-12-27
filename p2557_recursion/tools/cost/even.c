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
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

#ifndef NEWLANG_RECURSION_LIMIT
#define NEWLANG_RECURSION_LIMIT 1000
#endif
static _Noreturn void nl_recursion_limit(void)
{
    fputs("NewLang: recursion limit reached\n", stderr);
    abort();
}
enum { nl_depth_10 = 0 };
static void nl_fn_13(const size_t nl_local_1);
static void nl_fn_11(void);
static _Bool nl_fn_10(const unsigned nl_depth_10, const size_t nl_local_3);
static _Bool nl_fn_12(const unsigned nl_depth_10, const size_t nl_local_5);

static void nl_fn_13(const size_t nl_local_1)
{
    (void)nl_local_1;
    size_t nl_loop_carry_3 = ((size_t)UINTMAX_C(0));
    for (;;) {
        const size_t nl_local_2 = nl_loop_carry_3;
        (void)nl_local_2;
        const _Bool nl_binary_4 = nl_local_2 < nl_local_1;
        if (nl_binary_4) {
            const size_t nl_actual_2_0 = ((size_t)UINTMAX_C(900));
            const _Bool nl_call_2 = nl_fn_10(nl_depth_10 + 1, nl_actual_2_0);
            const _Bool nl_local_4 = nl_call_2;
            (void)nl_local_4;
            if (!(nl_local_4)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            const size_t nl_int_11_0 = nl_local_2;
            const size_t nl_int_11_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_11 = (size_t)((uintmax_t)nl_int_11_0 + (uintmax_t)nl_int_11_1);
            const size_t nl_loop_next_12_0 = nl_binary_11;
            nl_loop_carry_3 = nl_loop_next_12_0;
            continue;
        } else {
            return;
        }
    }
}

static void nl_fn_11(void)
{
    const size_t nl_actual_2_0 = ((size_t)UINTMAX_C(300000));
    nl_fn_13(nl_actual_2_0);
    return;
}

static _Bool nl_fn_10(const unsigned nl_depth_10, const size_t nl_local_3)
{
    (void)nl_local_3;
    if (nl_depth_10 > NEWLANG_RECURSION_LIMIT)
        nl_recursion_limit();
    const _Bool nl_binary_4 = nl_local_3 == ((size_t)UINTMAX_C(0));
    _Bool nl_if_value_1_5;
    if (nl_binary_4) {
        nl_if_value_1_5 = ((_Bool)1);
    } else {
        const size_t nl_int_5_0 = nl_local_3;
        const size_t nl_int_5_1 = ((size_t)UINTMAX_C(1));
        const size_t nl_binary_5 = (size_t)((uintmax_t)nl_int_5_0 - (uintmax_t)nl_int_5_1);
        const size_t nl_actual_2_0 = nl_binary_5;
        const _Bool nl_call_2 = nl_fn_12(nl_depth_10 + 1, nl_actual_2_0);
        nl_if_value_1_5 = nl_call_2;
    }
    return nl_if_value_1_5;
}

static _Bool nl_fn_12(const unsigned nl_depth_10, const size_t nl_local_5)
{
    (void)nl_local_5;
    if (nl_depth_10 > NEWLANG_RECURSION_LIMIT)
        nl_recursion_limit();
    const _Bool nl_binary_4 = nl_local_5 == ((size_t)UINTMAX_C(0));
    _Bool nl_if_value_1_5;
    if (nl_binary_4) {
        nl_if_value_1_5 = ((_Bool)0);
    } else {
        const size_t nl_int_5_0 = nl_local_5;
        const size_t nl_int_5_1 = ((size_t)UINTMAX_C(1));
        const size_t nl_binary_5 = (size_t)((uintmax_t)nl_int_5_0 - (uintmax_t)nl_int_5_1);
        const size_t nl_actual_2_0 = nl_binary_5;
        const _Bool nl_call_2 = nl_fn_10(nl_depth_10 + 1, nl_actual_2_0);
        nl_if_value_1_5 = nl_call_2;
    }
    return nl_if_value_1_5;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
