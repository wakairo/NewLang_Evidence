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
    size_t nl_loop_value_3;
    size_t nl_loop_carry_3 = ((size_t)UINTMAX_C(4));
    for (;;) {
        const size_t nl_local_1 = nl_loop_carry_3;
        (void)nl_local_1;
        const _Bool nl_binary_4 = nl_local_1 != ((size_t)UINTMAX_C(0));
        if (nl_binary_4) {
            const _Bool nl_binary_4 = nl_local_1 <= ((size_t)UINTMAX_C(4));
            if (!(nl_binary_4)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            const size_t nl_int_9_0 = nl_local_1;
            const size_t nl_int_9_1 = ((size_t)UINTMAX_C(2));
            const size_t nl_binary_9 = (size_t)((uintmax_t)nl_int_9_0 * (uintmax_t)nl_int_9_1);
            const size_t nl_local_2 = nl_binary_9;
            (void)nl_local_2;
            const size_t nl_int_14_0 = ((size_t)UINTMAX_C(24));
            const size_t nl_int_14_1 = nl_local_1;
            const _Bool nl_division_invalid_14 = nl_int_14_1 == 0;
            const size_t nl_binary_14 = nl_division_invalid_14 ? (abort(), 0) : (size_t)((uintmax_t)nl_int_14_0 / (uintmax_t)(nl_division_invalid_14 ? 1 : nl_int_14_1));
            const size_t nl_local_3 = nl_binary_14;
            (void)nl_local_3;
            (void)nl_local_2;
            (void)nl_local_3;
            const size_t nl_int_23_0 = nl_local_1;
            const size_t nl_int_23_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_23 = (size_t)((uintmax_t)nl_int_23_0 - (uintmax_t)nl_int_23_1);
            const size_t nl_loop_next_24_0 = nl_binary_23;
            nl_loop_carry_3 = nl_loop_next_24_0;
            continue;
        } else {
            nl_loop_value_3 = nl_local_1;
            break;
        }
    }
    const size_t nl_local_1 = nl_loop_value_3;
    if (nl_local_1 != 0) abort();
    (void)nl_local_1;
    (void)nl_local_1;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
