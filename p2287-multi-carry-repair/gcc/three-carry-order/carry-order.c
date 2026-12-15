#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_fn_11(const size_t nl_local_1);
static void nl_fn_10(void);

static size_t nl_fn_11(const size_t nl_local_1)
{
    printf("actual %zu\n", nl_local_1);
    (void)nl_local_1;
    return nl_local_1;
}

static void nl_fn_10(void)
{
    size_t nl_loop_value_8;
    const size_t nl_actual_2_0 = ((size_t)UINTMAX_C(4));
    const size_t nl_call_2 = nl_fn_11(nl_actual_2_0);
    size_t nl_loop_carry_8 = nl_call_2;
    const size_t nl_actual_4_0 = ((size_t)UINTMAX_C(9));
    const size_t nl_call_4 = nl_fn_11(nl_actual_4_0);
    size_t nl_loop_carry_8_1 = nl_call_4;
    const size_t nl_actual_6_0 = ((size_t)UINTMAX_C(1));
    const size_t nl_call_6 = nl_fn_11(nl_actual_6_0);
    size_t nl_loop_carry_8_2 = nl_call_6;
    for (;;) {
        const size_t nl_local_4 = nl_loop_carry_8;
        (void)nl_local_4;
        const size_t nl_local_5 = nl_loop_carry_8_1;
        (void)nl_local_5;
        const size_t nl_local_6 = nl_loop_carry_8_2;
        (void)nl_local_6;
        const _Bool nl_binary_4 = nl_local_6 != ((size_t)UINTMAX_C(0));
        if (nl_binary_4) {
            const size_t nl_actual_2_0 = nl_local_5;
            const size_t nl_call_2 = nl_fn_11(nl_actual_2_0);
            const size_t nl_loop_next_8_0 = nl_call_2;
            const size_t nl_actual_4_0 = nl_local_4;
            const size_t nl_call_4 = nl_fn_11(nl_actual_4_0);
            const size_t nl_loop_next_8_1 = nl_call_4;
            const size_t nl_actual_6_0 = ((size_t)UINTMAX_C(0));
            const size_t nl_call_6 = nl_fn_11(nl_actual_6_0);
            const size_t nl_loop_next_8_2 = nl_call_6;
            nl_loop_carry_8 = nl_loop_next_8_0;
            nl_loop_carry_8_1 = nl_loop_next_8_1;
            nl_loop_carry_8_2 = nl_loop_next_8_2;
            continue;
        } else {
            const _Bool nl_binary_4 = nl_local_5 == ((size_t)UINTMAX_C(4));
            if (nl_binary_4) {
                nl_loop_value_8 = nl_local_4;
                break;
            } else {
                nl_loop_value_8 = ((size_t)UINTMAX_C(0));
                break;
            }
        }
    }
    const size_t nl_local_4 = nl_loop_value_8;
    if (nl_local_4 != 9) abort();
    (void)nl_local_4;
    (void)nl_local_4;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
