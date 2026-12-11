#include <inttypes.h>
#include <stdio.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_fn_11(const _Bool nl_local_1);
static size_t nl_fn_12(const size_t nl_local_2);
static void nl_fn_10(void);

static size_t nl_fn_11(const _Bool nl_local_1)
{
    (void)nl_local_1;
    size_t nl_if_value_1_3;
    if (nl_local_1) {
        const size_t nl_binary_4 = ((size_t)UINTMAX_C(23)) / ((size_t)UINTMAX_C(4));
        const size_t nl_local_2 = nl_binary_4;
fprintf(stderr, "R10 %s %ju\n", "division_value", (uintmax_t)(nl_local_2));
        (void)nl_local_2;
        const size_t nl_binary_9 = ((size_t)UINTMAX_C(23)) % ((size_t)UINTMAX_C(4));
        const size_t nl_local_3 = nl_binary_9;
fprintf(stderr, "R10 %s %ju\n", "remainder_value", (uintmax_t)(nl_local_3));
        (void)nl_local_3;
        const size_t nl_binary_14 = nl_local_2 + nl_local_3;
        const size_t nl_local_4 = nl_binary_14;
fprintf(stderr, "R10 %s %ju\n", "then_quantity", (uintmax_t)(nl_local_4));
        (void)nl_local_4;
        nl_if_value_1_3 = nl_local_4;
    } else {
        const size_t nl_binary_4 = ((size_t)UINTMAX_C(10)) - ((size_t)UINTMAX_C(3));
        const size_t nl_local_2 = nl_binary_4;
fprintf(stderr, "R10 %s %ju\n", "subtraction_value", (uintmax_t)(nl_local_2));
        (void)nl_local_2;
        const size_t nl_binary_9 = nl_local_2 * ((size_t)UINTMAX_C(2));
        const size_t nl_local_3 = nl_binary_9;
fprintf(stderr, "R10 %s %ju\n", "else_quantity", (uintmax_t)(nl_local_3));
        (void)nl_local_3;
        nl_if_value_1_3 = nl_local_3;
    }
    return nl_if_value_1_3;
}

static size_t nl_fn_12(const size_t nl_local_2)
{
    (void)nl_local_2;
    return nl_local_2;
}

static void nl_fn_10(void)
{
    const _Bool nl_binary_6 = ((size_t)UINTMAX_C(2)) < ((size_t)UINTMAX_C(3));
    const _Bool nl_actual_3_0 = nl_binary_6;
    const size_t nl_call_3 = nl_fn_11(nl_actual_3_0);
    const size_t nl_actual_2_0 = nl_call_3;
    const size_t nl_call_2 = nl_fn_12(nl_actual_2_0);
    const size_t nl_local_3 = nl_call_2;
fprintf(stderr, "R10 %s %ju\n", "forward", (uintmax_t)(nl_local_3));
    (void)nl_local_3;
    const _Bool nl_binary_13 = ((size_t)UINTMAX_C(3)) < ((size_t)UINTMAX_C(2));
    const _Bool nl_actual_10_0 = nl_binary_13;
    const size_t nl_call_10 = nl_fn_11(nl_actual_10_0);
    const size_t nl_actual_9_0 = nl_call_10;
    const size_t nl_call_9 = nl_fn_12(nl_actual_9_0);
    const size_t nl_local_6 = nl_call_9;
fprintf(stderr, "R10 %s %ju\n", "backward", (uintmax_t)(nl_local_6));
    (void)nl_local_6;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
