#include <inttypes.h>
#include <stdio.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static uint8_t nl_fn_11(const _Bool nl_local_1);
static void nl_fn_10(void);

static uint8_t nl_fn_11(const _Bool nl_local_1)
{
    (void)nl_local_1;
    size_t nl_if_value_1_3;
    if (nl_local_1) {
        const uint8_t nl_local_2 = 61;
fprintf(stderr, "R10 %s %ju\n", "early_value", (uintmax_t)(nl_local_2));
        (void)nl_local_2;
        return nl_local_2;
    } else {
        nl_if_value_1_3 = ((size_t)UINTMAX_C(5));
    }
    const size_t nl_local_2 = nl_if_value_1_3;
fprintf(stderr, "R10 %s %ju\n", "ordinary_quantity", (uintmax_t)(nl_local_2));
    (void)nl_local_2;
    const uint8_t nl_local_3 = 47;
fprintf(stderr, "R10 %s %ju\n", "tail_value", (uintmax_t)(nl_local_3));
    (void)nl_local_3;
    return nl_local_3;
}

static void nl_fn_10(void)
{
    const _Bool nl_binary_5 = ((size_t)UINTMAX_C(2)) < ((size_t)UINTMAX_C(3));
    const _Bool nl_actual_2_0 = nl_binary_5;
    const uint8_t nl_call_2 = nl_fn_11(nl_actual_2_0);
    const uint8_t nl_local_4 = nl_call_2;
fprintf(stderr, "R10 %s %ju\n", "true_result", (uintmax_t)(nl_local_4));
    (void)nl_local_4;
    const _Bool nl_binary_11 = ((size_t)UINTMAX_C(3)) < ((size_t)UINTMAX_C(2));
    const _Bool nl_actual_8_0 = nl_binary_11;
    const uint8_t nl_call_8 = nl_fn_11(nl_actual_8_0);
    const uint8_t nl_local_8 = nl_call_8;
fprintf(stderr, "R10 %s %ju\n", "false_result", (uintmax_t)(nl_local_8));
    (void)nl_local_8;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
