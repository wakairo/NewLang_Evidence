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
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_fn_10(void);
static void nl_fn_11(void);

static size_t nl_fn_10(void)
{
    size_t nl_loop_value_5;
    size_t nl_loop_carry_5 = ((size_t)UINTMAX_C(67));
    size_t nl_loop_carry_5_1 = ((size_t)UINTMAX_C(21));
    size_t nl_loop_carry_5_2 = ((size_t)UINTMAX_C(2));
    for (;;) {
        const size_t nl_local_1 = nl_loop_carry_5;
        (void)nl_local_1;
        const size_t nl_local_2 = nl_loop_carry_5_1;
        (void)nl_local_2;
        const size_t nl_local_3 = nl_loop_carry_5_2;
        (void)nl_local_3;
        const size_t nl_local_4 = nl_local_3;
        (void)nl_local_4;
        const size_t nl_int_7_0 = nl_local_4;
        const size_t nl_int_7_1 = ((size_t)UINTMAX_C(2));
        const size_t nl_binary_7 = measure_subtraction(nl_int_7_0, nl_int_7_1);
        const size_t nl_local_5 = nl_binary_7;
        (void)nl_local_5;
        const _Bool nl_binary_12 = nl_local_3 < ((size_t)UINTMAX_C(4));
        if (nl_binary_12) {
            const _Bool nl_binary_4 = nl_local_2 < ((size_t)UINTMAX_C(24));
            if (nl_binary_4) {
                const size_t nl_loop_next_9_0 = nl_local_1;
                const size_t nl_int_5_0 = nl_local_2;
                const size_t nl_int_5_1 = ((size_t)UINTMAX_C(7));
                const size_t nl_binary_5 = (size_t)((uintmax_t)nl_int_5_0 + (uintmax_t)nl_int_5_1);
                const size_t nl_loop_next_9_1 = nl_binary_5;
                const size_t nl_int_8_0 = nl_local_3;
                const size_t nl_int_8_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_8 = (size_t)((uintmax_t)nl_int_8_0 + (uintmax_t)nl_int_8_1);
                const size_t nl_loop_next_9_2 = nl_binary_8;
                nl_loop_carry_5 = nl_loop_next_9_0;
                nl_loop_carry_5_1 = nl_loop_next_9_1;
                nl_loop_carry_5_2 = nl_loop_next_9_2;
                continue;
            } else {
                const size_t nl_loop_next_7_0 = nl_local_1;
                const size_t nl_loop_next_7_1 = ((size_t)UINTMAX_C(57));
                const size_t nl_int_6_0 = nl_local_3;
                const size_t nl_int_6_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_6 = (size_t)((uintmax_t)nl_int_6_0 + (uintmax_t)nl_int_6_1);
                const size_t nl_loop_next_7_2 = nl_binary_6;
                nl_loop_carry_5 = nl_loop_next_7_0;
                nl_loop_carry_5_1 = nl_loop_next_7_1;
                nl_loop_carry_5_2 = nl_loop_next_7_2;
                continue;
            }
        } else {
            const _Bool nl_binary_4 = nl_local_2 == ((size_t)UINTMAX_C(57));
            _Bool nl_if_value_3_5;
            if (nl_binary_4) {
                const _Bool nl_binary_4 = nl_local_1 == ((size_t)UINTMAX_C(67));
                nl_if_value_3_5 = nl_binary_4;
            } else {
                nl_if_value_3_5 = 0;
            }
            if (nl_if_value_3_5) {
                nl_loop_value_5 = nl_local_5;
                break;
            } else {
                nl_loop_value_5 = ((size_t)UINTMAX_C(91));
                break;
            }
        }
    }
    return nl_loop_value_5;
}

static void nl_fn_11(void)
{
    const size_t nl_call_2 = nl_fn_10();
    const size_t nl_local_1 = nl_call_2;
    if (nl_local_1 != 2) abort();
    (void)nl_local_1;
    (void)nl_local_1;
    if (subtractions != 3) abort();
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
