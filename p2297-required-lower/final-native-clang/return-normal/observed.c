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

static size_t nl_fn_10(const _Bool nl_local_1);
static void nl_fn_11(void);

static size_t nl_fn_10(const _Bool nl_local_1)
{
    (void)nl_local_1;
    size_t nl_loop_value_3;
    size_t nl_loop_carry_3 = ((size_t)UINTMAX_C(1));
    for (;;) {
        const size_t nl_local_2 = nl_loop_carry_3;
        (void)nl_local_2;
        if (nl_local_1) {
            return ((size_t)UINTMAX_C(9));
        } else {
        }
        const size_t nl_int_9_0 = nl_local_2;
        const size_t nl_int_9_1 = ((size_t)UINTMAX_C(1));
        const size_t nl_binary_9 = measure_subtraction(nl_int_9_0, nl_int_9_1);
        const size_t nl_local_3 = nl_binary_9;
        (void)nl_local_3;
        const _Bool nl_binary_14 = nl_local_2 < ((size_t)UINTMAX_C(3));
        if (nl_binary_14) {
            const size_t nl_int_4_0 = nl_local_2;
            const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
            const size_t nl_loop_next_5_0 = nl_binary_4;
            nl_loop_carry_3 = nl_loop_next_5_0;
            continue;
        } else {
            nl_loop_value_3 = nl_local_3;
            break;
        }
    }
    return nl_loop_value_3;
}

static void nl_fn_11(void)
{
    const _Bool nl_binary_5 = ((size_t)UINTMAX_C(0)) == ((size_t)UINTMAX_C(1));
    const _Bool nl_actual_2_0 = nl_binary_5;
    const size_t nl_call_2 = nl_fn_10(nl_actual_2_0);
    const size_t nl_local_2 = nl_call_2;
    if (nl_local_2 != 2) abort();
    (void)nl_local_2;
    (void)nl_local_2;
    if (subtractions != 3) abort();
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
