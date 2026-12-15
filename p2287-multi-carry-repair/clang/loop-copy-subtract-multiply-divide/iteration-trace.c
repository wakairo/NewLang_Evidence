#include <stdio.h>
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
    size_t nl_loop_carry_3 = ((size_t)UINTMAX_C(8));
    for (;;) {
        const size_t nl_local_1 = nl_loop_carry_3;
        printf("phase %zu\n", nl_local_1);
        (void)nl_local_1;
        const _Bool nl_binary_4 = ((size_t)UINTMAX_C(2)) <= nl_local_1;
        if (nl_binary_4) {
            const _Bool nl_binary_4 = nl_local_1 <= ((size_t)UINTMAX_C(8));
            if (!(nl_binary_4)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            const size_t nl_local_2 = nl_local_1;
            (void)nl_local_2;
            const size_t nl_int_12_0 = nl_local_2;
            const size_t nl_int_12_1 = ((size_t)UINTMAX_C(2));
            const size_t nl_binary_12 = (size_t)((uintmax_t)nl_int_12_0 - (uintmax_t)nl_int_12_1);
            const size_t nl_local_3 = nl_binary_12;
            printf("adjusted %zu\n", nl_local_3);
            (void)nl_local_3;
            const size_t nl_int_17_0 = nl_local_2;
            const size_t nl_int_17_1 = ((size_t)UINTMAX_C(3));
            const size_t nl_binary_17 = (size_t)((uintmax_t)nl_int_17_0 * (uintmax_t)nl_int_17_1);
            const size_t nl_local_4 = nl_binary_17;
            printf("product %zu\n", nl_local_4);
            (void)nl_local_4;
            const size_t nl_int_22_0 = ((size_t)UINTMAX_C(24));
            const size_t nl_int_22_1 = nl_local_2;
            const _Bool nl_division_invalid_22 = nl_int_22_1 == 0;
            const size_t nl_binary_22 = nl_division_invalid_22 ? (abort(), 0) : (size_t)((uintmax_t)nl_int_22_0 / (uintmax_t)(nl_division_invalid_22 ? 1 : nl_int_22_1));
            const size_t nl_local_5 = nl_binary_22;
            printf("quotient %zu\n", nl_local_5);
            (void)nl_local_5;
            (void)nl_local_4;
            (void)nl_local_5;
            const size_t nl_loop_next_30_0 = nl_local_3;
            nl_loop_carry_3 = nl_loop_next_30_0;
            continue;
        } else {
            nl_loop_value_3 = nl_local_1;
            break;
        }
    }
    const size_t nl_local_1 = nl_loop_value_3;
    (void)nl_local_1;
    (void)nl_local_1;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
