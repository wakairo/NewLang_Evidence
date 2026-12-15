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
    size_t nl_loop_value_18;
    size_t nl_loop_carry_18 = ((size_t)UINTMAX_C(6));
    size_t nl_loop_carry_18_1 = ((size_t)UINTMAX_C(0));
    size_t nl_loop_carry_18_2 = ((size_t)UINTMAX_C(1));
    size_t nl_loop_carry_18_3 = ((size_t)UINTMAX_C(2));
    size_t nl_loop_carry_18_4 = ((size_t)UINTMAX_C(3));
    size_t nl_loop_carry_18_5 = ((size_t)UINTMAX_C(4));
    size_t nl_loop_carry_18_6 = ((size_t)UINTMAX_C(5));
    size_t nl_loop_carry_18_7 = ((size_t)UINTMAX_C(6));
    size_t nl_loop_carry_18_8 = ((size_t)UINTMAX_C(7));
    size_t nl_loop_carry_18_9 = ((size_t)UINTMAX_C(8));
    size_t nl_loop_carry_18_10 = ((size_t)UINTMAX_C(9));
    size_t nl_loop_carry_18_11 = ((size_t)UINTMAX_C(10));
    size_t nl_loop_carry_18_12 = ((size_t)UINTMAX_C(11));
    size_t nl_loop_carry_18_13 = ((size_t)UINTMAX_C(12));
    size_t nl_loop_carry_18_14 = ((size_t)UINTMAX_C(13));
    size_t nl_loop_carry_18_15 = ((size_t)UINTMAX_C(14));
    for (;;) {
        const size_t nl_local_1 = nl_loop_carry_18;
        (void)nl_local_1;
        const size_t nl_local_2 = nl_loop_carry_18_1;
        (void)nl_local_2;
        const size_t nl_local_3 = nl_loop_carry_18_2;
        (void)nl_local_3;
        const size_t nl_local_4 = nl_loop_carry_18_3;
        (void)nl_local_4;
        const size_t nl_local_5 = nl_loop_carry_18_4;
        (void)nl_local_5;
        const size_t nl_local_6 = nl_loop_carry_18_5;
        (void)nl_local_6;
        const size_t nl_local_7 = nl_loop_carry_18_6;
        (void)nl_local_7;
        const size_t nl_local_8 = nl_loop_carry_18_7;
        (void)nl_local_8;
        const size_t nl_local_9 = nl_loop_carry_18_8;
        (void)nl_local_9;
        const size_t nl_local_10 = nl_loop_carry_18_9;
        (void)nl_local_10;
        const size_t nl_local_11 = nl_loop_carry_18_10;
        (void)nl_local_11;
        const size_t nl_local_12 = nl_loop_carry_18_11;
        (void)nl_local_12;
        const size_t nl_local_13 = nl_loop_carry_18_12;
        (void)nl_local_13;
        const size_t nl_local_14 = nl_loop_carry_18_13;
        (void)nl_local_14;
        const size_t nl_local_15 = nl_loop_carry_18_14;
        (void)nl_local_15;
        const size_t nl_local_16 = nl_loop_carry_18_15;
        (void)nl_local_16;
        const _Bool nl_binary_4 = nl_local_1 >= ((size_t)UINTMAX_C(3));
        if (nl_binary_4) {
            const _Bool nl_binary_4 = nl_local_1 <= ((size_t)UINTMAX_C(8));
            if (!(nl_binary_4)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            const size_t nl_int_9_0 = ((size_t)UINTMAX_C(24));
            const size_t nl_int_9_1 = nl_local_1;
            const _Bool nl_division_invalid_9 = nl_int_9_1 == 0;
            const size_t nl_binary_9 = nl_division_invalid_9 ? (abort(), 0) : (size_t)((uintmax_t)nl_int_9_0 / (uintmax_t)(nl_division_invalid_9 ? 1 : nl_int_9_1));
            const size_t nl_local_17 = nl_binary_9;
            (void)nl_local_17;
            (void)nl_local_17;
            const size_t nl_int_16_0 = nl_local_1;
            const size_t nl_int_16_1 = ((size_t)UINTMAX_C(2));
            const size_t nl_binary_16 = (size_t)((uintmax_t)nl_int_16_0 - (uintmax_t)nl_int_16_1);
            const size_t nl_loop_next_32_0 = nl_binary_16;
            const size_t nl_loop_next_32_1 = nl_local_2;
            const size_t nl_loop_next_32_2 = nl_local_3;
            const size_t nl_loop_next_32_3 = nl_local_4;
            const size_t nl_loop_next_32_4 = nl_local_5;
            const size_t nl_loop_next_32_5 = nl_local_6;
            const size_t nl_loop_next_32_6 = nl_local_7;
            const size_t nl_loop_next_32_7 = nl_local_8;
            const size_t nl_loop_next_32_8 = nl_local_9;
            const size_t nl_loop_next_32_9 = nl_local_10;
            const size_t nl_loop_next_32_10 = nl_local_11;
            const size_t nl_loop_next_32_11 = nl_local_12;
            const size_t nl_loop_next_32_12 = nl_local_13;
            const size_t nl_loop_next_32_13 = nl_local_14;
            const size_t nl_loop_next_32_14 = nl_local_15;
            const size_t nl_loop_next_32_15 = nl_local_16;
            nl_loop_carry_18 = nl_loop_next_32_0;
            nl_loop_carry_18_1 = nl_loop_next_32_1;
            nl_loop_carry_18_2 = nl_loop_next_32_2;
            nl_loop_carry_18_3 = nl_loop_next_32_3;
            nl_loop_carry_18_4 = nl_loop_next_32_4;
            nl_loop_carry_18_5 = nl_loop_next_32_5;
            nl_loop_carry_18_6 = nl_loop_next_32_6;
            nl_loop_carry_18_7 = nl_loop_next_32_7;
            nl_loop_carry_18_8 = nl_loop_next_32_8;
            nl_loop_carry_18_9 = nl_loop_next_32_9;
            nl_loop_carry_18_10 = nl_loop_next_32_10;
            nl_loop_carry_18_11 = nl_loop_next_32_11;
            nl_loop_carry_18_12 = nl_loop_next_32_12;
            nl_loop_carry_18_13 = nl_loop_next_32_13;
            nl_loop_carry_18_14 = nl_loop_next_32_14;
            nl_loop_carry_18_15 = nl_loop_next_32_15;
            continue;
        } else {
            const _Bool nl_binary_4 = nl_local_1 >= ((size_t)UINTMAX_C(1));
            if (nl_binary_4) {
                const size_t nl_int_4_0 = ((size_t)UINTMAX_C(24));
                const size_t nl_int_4_1 = nl_local_1;
                const _Bool nl_division_invalid_4 = nl_int_4_1 == 0;
                const size_t nl_binary_4 = nl_division_invalid_4 ? (abort(), 0) : (size_t)((uintmax_t)nl_int_4_0 / (uintmax_t)(nl_division_invalid_4 ? 1 : nl_int_4_1));
                const size_t nl_local_17 = nl_binary_4;
                (void)nl_local_17;
                (void)nl_local_17;
                const size_t nl_int_11_0 = nl_local_1;
                const size_t nl_int_11_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_11 = (size_t)((uintmax_t)nl_int_11_0 - (uintmax_t)nl_int_11_1);
                const size_t nl_loop_next_27_0 = nl_binary_11;
                const size_t nl_loop_next_27_1 = nl_local_2;
                const size_t nl_loop_next_27_2 = nl_local_3;
                const size_t nl_loop_next_27_3 = nl_local_4;
                const size_t nl_loop_next_27_4 = nl_local_5;
                const size_t nl_loop_next_27_5 = nl_local_6;
                const size_t nl_loop_next_27_6 = nl_local_7;
                const size_t nl_loop_next_27_7 = nl_local_8;
                const size_t nl_loop_next_27_8 = nl_local_9;
                const size_t nl_loop_next_27_9 = nl_local_10;
                const size_t nl_loop_next_27_10 = nl_local_11;
                const size_t nl_loop_next_27_11 = nl_local_12;
                const size_t nl_loop_next_27_12 = nl_local_13;
                const size_t nl_loop_next_27_13 = nl_local_14;
                const size_t nl_loop_next_27_14 = nl_local_15;
                const size_t nl_loop_next_27_15 = nl_local_16;
                nl_loop_carry_18 = nl_loop_next_27_0;
                nl_loop_carry_18_1 = nl_loop_next_27_1;
                nl_loop_carry_18_2 = nl_loop_next_27_2;
                nl_loop_carry_18_3 = nl_loop_next_27_3;
                nl_loop_carry_18_4 = nl_loop_next_27_4;
                nl_loop_carry_18_5 = nl_loop_next_27_5;
                nl_loop_carry_18_6 = nl_loop_next_27_6;
                nl_loop_carry_18_7 = nl_loop_next_27_7;
                nl_loop_carry_18_8 = nl_loop_next_27_8;
                nl_loop_carry_18_9 = nl_loop_next_27_9;
                nl_loop_carry_18_10 = nl_loop_next_27_10;
                nl_loop_carry_18_11 = nl_loop_next_27_11;
                nl_loop_carry_18_12 = nl_loop_next_27_12;
                nl_loop_carry_18_13 = nl_loop_next_27_13;
                nl_loop_carry_18_14 = nl_loop_next_27_14;
                nl_loop_carry_18_15 = nl_loop_next_27_15;
                continue;
            } else {
                nl_loop_value_18 = nl_local_1;
                break;
            }
        }
    }
    const size_t nl_local_1 = nl_loop_value_18;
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
