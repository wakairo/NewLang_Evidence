#include <stddef.h>
#include <stdlib.h>
static unsigned divisions;
static size_t observe_quotient(size_t numerator, size_t divisor)
{
    if (!divisor) abort();
    ++divisions;
    return numerator / divisor;
}
#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static void nl_fn_10(void);

static void nl_fn_10(void)
{
    const size_t nl_local_1 = ((size_t)UINTMAX_C(76));
    (void)nl_local_1;
    size_t nl_loop_value_7;
    size_t nl_loop_carry_7 = ((size_t)UINTMAX_C(9));
    size_t nl_loop_carry_7_1 = ((size_t)UINTMAX_C(12));
    for (;;) {
        const size_t nl_local_2 = nl_loop_carry_7;
        (void)nl_local_2;
        const size_t nl_local_3 = nl_loop_carry_7_1;
        (void)nl_local_3;
        const size_t nl_local_4 = nl_local_3;
        (void)nl_local_4;
        const size_t nl_int_7_0 = nl_local_1;
        const size_t nl_int_7_1 = nl_local_4;
        const _Bool nl_division_invalid_7 = nl_int_7_1 == 0;
        const size_t nl_binary_7 = nl_division_invalid_7 ? (abort(), 0) : observe_quotient(nl_int_7_0, nl_division_invalid_7 ? 1 : nl_int_7_1);
        const size_t nl_local_5 = nl_binary_7;
        (void)nl_local_5;
        const _Bool nl_binary_12 = ((size_t)UINTMAX_C(4)) < nl_local_3;
        if (nl_binary_12) {
            const size_t nl_loop_next_4_0 = ((size_t)UINTMAX_C(0));
            const size_t nl_loop_next_4_1 = ((size_t)UINTMAX_C(4));
            nl_loop_carry_7 = nl_loop_next_4_0;
            nl_loop_carry_7_1 = nl_loop_next_4_1;
            continue;
        } else {
            nl_loop_value_7 = nl_local_5;
            break;
        }
    }
    const size_t nl_local_2 = nl_loop_value_7;
    if (nl_local_2 != 19) abort();
    (void)nl_local_2;
    const _Bool nl_binary_12 = nl_local_2 == ((size_t)UINTMAX_C(19));
    if (!(nl_binary_12)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    if (divisions != 2) abort();
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
