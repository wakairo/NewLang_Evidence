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
    size_t nl_loop_value_4;
    size_t nl_loop_carry_4 = ((size_t)UINTMAX_C(8));
    size_t nl_loop_carry_4_1 = ((size_t)UINTMAX_C(2));
    for (;;) {
        const size_t nl_local_1 = nl_loop_carry_4;
        (void)nl_local_1;
        const size_t nl_local_2 = nl_loop_carry_4_1;
        (void)nl_local_2;
        (void)nl_local_1;
        const _Bool nl_binary_6 = ((size_t)UINTMAX_C(2)) <= nl_local_2;
        if (!(nl_binary_6)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        const size_t nl_int_11_0 = nl_local_2;
        const size_t nl_int_11_1 = ((size_t)UINTMAX_C(2));
        const size_t nl_binary_11 = (size_t)((uintmax_t)nl_int_11_0 - (uintmax_t)nl_int_11_1);
        const size_t nl_local_3 = nl_binary_11;
        (void)nl_local_3;
        const _Bool nl_binary_16 = nl_local_2 < ((size_t)UINTMAX_C(5));
        if (nl_binary_16) {
            const size_t nl_loop_next_6_0 = ((size_t)UINTMAX_C(9));
            const size_t nl_int_5_0 = nl_local_2;
            const size_t nl_int_5_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_5 = (size_t)((uintmax_t)nl_int_5_0 + (uintmax_t)nl_int_5_1);
            const size_t nl_loop_next_6_1 = nl_binary_5;
            nl_loop_carry_4 = nl_loop_next_6_0;
            nl_loop_carry_4_1 = nl_loop_next_6_1;
            continue;
        } else {
            nl_loop_value_4 = nl_local_3;
            break;
        }
    }
    const size_t nl_local_1 = nl_loop_value_4;
    (void)nl_local_1;
    const _Bool nl_binary_9 = nl_local_1 == ((size_t)UINTMAX_C(3));
    if (!(nl_binary_9)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
