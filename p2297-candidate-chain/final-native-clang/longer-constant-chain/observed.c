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
    size_t nl_loop_value_3;
    size_t nl_loop_carry_3 = ((size_t)UINTMAX_C(30));
    for (;;) {
        const size_t nl_local_1 = nl_loop_carry_3;
        (void)nl_local_1;
        const size_t nl_int_4_0 = nl_local_1;
        const size_t nl_int_4_1 = ((size_t)UINTMAX_C(2));
        const size_t nl_binary_4 = measure_subtraction(nl_int_4_0, nl_int_4_1);
        const size_t nl_local_2 = nl_binary_4;
        (void)nl_local_2;
        const _Bool nl_binary_9 = nl_local_1 < ((size_t)UINTMAX_C(3));
        if (nl_binary_9) {
            const size_t nl_loop_next_3_0 = ((size_t)UINTMAX_C(1));
            nl_loop_carry_3 = nl_loop_next_3_0;
            continue;
        } else {
            const _Bool nl_binary_4 = nl_local_1 > ((size_t)UINTMAX_C(26));
            if (nl_binary_4) {
                const size_t nl_loop_next_3_0 = ((size_t)UINTMAX_C(26));
                nl_loop_carry_3 = nl_loop_next_3_0;
                continue;
            } else {
                const _Bool nl_binary_4 = nl_local_1 > ((size_t)UINTMAX_C(22));
                if (nl_binary_4) {
                    const size_t nl_loop_next_3_0 = ((size_t)UINTMAX_C(22));
                    nl_loop_carry_3 = nl_loop_next_3_0;
                    continue;
                } else {
                    const _Bool nl_binary_4 = nl_local_1 > ((size_t)UINTMAX_C(19));
                    if (nl_binary_4) {
                        const size_t nl_loop_next_3_0 = ((size_t)UINTMAX_C(19));
                        nl_loop_carry_3 = nl_loop_next_3_0;
                        continue;
                    } else {
                        const _Bool nl_binary_4 = nl_local_1 > ((size_t)UINTMAX_C(15));
                        if (nl_binary_4) {
                            const size_t nl_loop_next_3_0 = ((size_t)UINTMAX_C(15));
                            nl_loop_carry_3 = nl_loop_next_3_0;
                            continue;
                        } else {
                            const _Bool nl_binary_4 = nl_local_1 > ((size_t)UINTMAX_C(11));
                            if (nl_binary_4) {
                                const size_t nl_loop_next_3_0 = ((size_t)UINTMAX_C(11));
                                nl_loop_carry_3 = nl_loop_next_3_0;
                                continue;
                            } else {
                                const _Bool nl_binary_4 = nl_local_1 > ((size_t)UINTMAX_C(8));
                                if (nl_binary_4) {
                                    const size_t nl_loop_next_3_0 = ((size_t)UINTMAX_C(8));
                                    nl_loop_carry_3 = nl_loop_next_3_0;
                                    continue;
                                } else {
                                    const _Bool nl_binary_4 = nl_local_1 > ((size_t)UINTMAX_C(5));
                                    if (nl_binary_4) {
                                        const size_t nl_loop_next_3_0 = ((size_t)UINTMAX_C(5));
                                        nl_loop_carry_3 = nl_loop_next_3_0;
                                        continue;
                                    } else {
                                        const _Bool nl_binary_4 = nl_local_1 > ((size_t)UINTMAX_C(3));
                                        if (nl_binary_4) {
                                            const size_t nl_loop_next_3_0 = ((size_t)UINTMAX_C(3));
                                            nl_loop_carry_3 = nl_loop_next_3_0;
                                            continue;
                                        } else {
                                            nl_loop_value_3 = nl_local_2;
                                            break;
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    const size_t nl_local_1 = nl_loop_value_3;
    if (nl_local_1 != 1) abort();
    (void)nl_local_1;
    const _Bool nl_binary_8 = nl_local_1 == ((size_t)UINTMAX_C(1));
    if (!(nl_binary_8)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    if (subtractions != 9) abort();
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
