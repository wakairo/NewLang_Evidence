#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_fn_11(const size_t nl_local_1);
static void nl_fn_10(void);

static size_t nl_fn_11(const size_t nl_local_1)
{
    (void)nl_local_1;
    const size_t nl_binary_4 = ((size_t)UINTMAX_C(6)) + ((size_t)UINTMAX_C(6));
    const size_t nl_local_2 = nl_binary_4;
    (void)nl_local_2;
    size_t nl_loop_value_9;
    size_t nl_loop_carry_9 = ((size_t)UINTMAX_C(7));
    size_t nl_loop_carry_9_1 = nl_local_2;
    for (;;) {
        const size_t nl_local_3 = nl_loop_carry_9;
        (void)nl_local_3;
        const size_t nl_local_4 = nl_loop_carry_9_1;
        (void)nl_local_4;
        const size_t nl_local_5 = nl_local_4;
        (void)nl_local_5;
        const _Bool nl_binary_7 = ((size_t)UINTMAX_C(4)) < nl_local_4;
        if (nl_binary_7) {
            const size_t nl_int_4_0 = nl_local_1;
            const size_t nl_int_4_1 = nl_local_5;
            const _Bool nl_division_invalid_4 = nl_int_4_1 == 0;
            const size_t nl_binary_4 = nl_division_invalid_4 ? (abort(), 0) : (size_t)((uintmax_t)nl_int_4_0 / (uintmax_t)(nl_division_invalid_4 ? 1 : nl_int_4_1));
            const size_t nl_local_6 = nl_binary_4;
            (void)nl_local_6;
            (void)nl_local_6;
            const size_t nl_local_7 = ((size_t)UINTMAX_C(4));
            (void)nl_local_7;
            const size_t nl_loop_next_14_0 = ((size_t)UINTMAX_C(0));
            const size_t nl_loop_next_14_1 = nl_local_7;
            nl_loop_carry_9 = nl_loop_next_14_0;
            nl_loop_carry_9_1 = nl_loop_next_14_1;
            continue;
        } else {
            const size_t nl_int_4_0 = nl_local_1;
            const size_t nl_int_4_1 = nl_local_5;
            const _Bool nl_division_invalid_4 = nl_int_4_1 == 0;
            const size_t nl_binary_4 = nl_division_invalid_4 ? (abort(), 0) : (size_t)((uintmax_t)nl_int_4_0 / (uintmax_t)(nl_division_invalid_4 ? 1 : nl_int_4_1));
            nl_loop_value_9 = nl_binary_4;
            break;
        }
    }
    return nl_loop_value_9;
}

static void nl_fn_10(void)
{
    const size_t nl_actual_2_0 = ((size_t)UINTMAX_C(76));
    const size_t nl_call_2 = nl_fn_11(nl_actual_2_0);
    const size_t nl_local_3 = nl_call_2;
    if (nl_local_3 != 19) abort();
    (void)nl_local_3;
    const _Bool nl_binary_8 = nl_local_3 == ((size_t)UINTMAX_C(19));
    if (!(nl_binary_8)) {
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
