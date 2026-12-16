#include <stddef.h>
#include <stdlib.h>
static unsigned subtractions;
static size_t measure_subtraction(size_t left, size_t right)
{
    if (left < right) abort();
    ++subtractions;
    return left - right;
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
    size_t nl_loop_value_5;
    size_t nl_loop_carry_5 = ((size_t)UINTMAX_C(8));
    size_t nl_loop_carry_5_1 = ((size_t)UINTMAX_C(0));
    size_t nl_loop_carry_5_2 = ((size_t)UINTMAX_C(4));
    for (;;) {
        const size_t nl_local_1 = nl_loop_carry_5;
        (void)nl_local_1;
        const size_t nl_local_2 = nl_loop_carry_5_1;
        (void)nl_local_2;
        const size_t nl_local_3 = nl_loop_carry_5_2;
        (void)nl_local_3;
        const _Bool nl_binary_4 = nl_local_3 <= ((size_t)UINTMAX_C(4));
        if (!(nl_binary_4)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        const size_t nl_int_9_0 = nl_local_1;
        const size_t nl_int_9_1 = nl_local_3;
        const size_t nl_binary_9 = measure_subtraction(nl_int_9_0, nl_int_9_1);
        const size_t nl_local_4 = nl_binary_9;
        (void)nl_local_4;
        const _Bool nl_binary_14 = nl_local_2 == ((size_t)UINTMAX_C(0));
        if (nl_binary_14) {
            const size_t nl_loop_next_5_0 = ((size_t)UINTMAX_C(4));
            const size_t nl_loop_next_5_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_loop_next_5_2 = ((size_t)UINTMAX_C(4));
            nl_loop_carry_5 = nl_loop_next_5_0;
            nl_loop_carry_5_1 = nl_loop_next_5_1;
            nl_loop_carry_5_2 = nl_loop_next_5_2;
            continue;
        } else {
            nl_loop_value_5 = nl_local_4;
            break;
        }
    }
    const size_t nl_local_1 = nl_loop_value_5;
    if (nl_local_1 != 0) abort();
    (void)nl_local_1;
    const _Bool nl_binary_10 = nl_local_1 == ((size_t)UINTMAX_C(0));
    if (!(nl_binary_10)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    if (subtractions != 2) abort();
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
