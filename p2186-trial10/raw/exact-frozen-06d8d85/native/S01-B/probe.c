#include <inttypes.h>
#include <stdio.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static uint8_t nl_fn_10(const uint8_t nl_local_1);
static void nl_fn_11(void);

static uint8_t nl_fn_10(const uint8_t nl_local_1)
{
    (void)nl_local_1;
    return nl_local_1;
}

static void nl_fn_11(void)
{
    const _Bool nl_binary_5 = ((size_t)UINTMAX_C(2)) < ((size_t)UINTMAX_C(3));
    uint8_t nl_if_value_1_6;
    if (nl_binary_5) {
        const uint8_t nl_local_1 = 17;
fprintf(stderr, "R10 %s %ju\n", "inline_first", (uintmax_t)(nl_local_1));
        (void)nl_local_1;
        nl_if_value_1_6 = nl_local_1;
    } else {
        nl_if_value_1_6 = 29;
    }
    const uint8_t nl_actual_2_0 = nl_if_value_1_6;
    const uint8_t nl_call_2 = nl_fn_10(nl_actual_2_0);
    const uint8_t nl_local_2 = nl_call_2;
fprintf(stderr, "R10 %s %ju\n", "direct_true", (uintmax_t)(nl_local_2));
    (void)nl_local_2;
    const _Bool nl_binary_12 = ((size_t)UINTMAX_C(3)) < ((size_t)UINTMAX_C(2));
    uint8_t nl_if_value_1_13;
    if (nl_binary_12) {
        nl_if_value_1_13 = 17;
    } else {
        const uint8_t nl_local_3 = 29;
fprintf(stderr, "R10 %s %ju\n", "inline_second", (uintmax_t)(nl_local_3));
        (void)nl_local_3;
        nl_if_value_1_13 = nl_local_3;
    }
    const uint8_t nl_actual_9_0 = nl_if_value_1_13;
    const uint8_t nl_call_9 = nl_fn_10(nl_actual_9_0);
    const uint8_t nl_local_4 = nl_call_9;
fprintf(stderr, "R10 %s %ju\n", "direct_false", (uintmax_t)(nl_local_4));
    (void)nl_local_4;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
