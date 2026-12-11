#include <inttypes.h>
#include <stdio.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static _Bool nl_fn_11(const size_t nl_local_1, const size_t nl_local_2);
static void nl_fn_10(void);

static _Bool nl_fn_11(const size_t nl_local_1, const size_t nl_local_2)
{
    (void)nl_local_1;
    (void)nl_local_2;
    const _Bool nl_binary_4 = nl_local_1 < nl_local_2;
    const _Bool nl_local_3 = nl_binary_4;
fprintf(stderr, "R10 %s %ju\n", "actual_bit", (uintmax_t)(nl_local_3));
    (void)nl_local_3;
    return nl_local_3;
}

static void nl_fn_10(void)
{
    const size_t nl_actual_2_0 = ((size_t)UINTMAX_C(14));
    const size_t nl_actual_2_1 = ((size_t)UINTMAX_C(15));
    const _Bool nl_call_2 = nl_fn_11(nl_actual_2_0, nl_actual_2_1);
    const _Bool nl_local_4 = nl_call_2;
fprintf(stderr, "R10 %s %ju\n", "first_result", (uintmax_t)(nl_local_4));
    (void)nl_local_4;
    const size_t nl_actual_7_0 = ((size_t)UINTMAX_C(15));
    const size_t nl_actual_7_1 = ((size_t)UINTMAX_C(14));
    const _Bool nl_call_7 = nl_fn_11(nl_actual_7_0, nl_actual_7_1);
    const _Bool nl_local_8 = nl_call_7;
fprintf(stderr, "R10 %s %ju\n", "second_result", (uintmax_t)(nl_local_8));
    (void)nl_local_8;
    uint8_t nl_if_value_1_13;
    if (nl_local_4) {
        nl_if_value_1_13 = 101;
    } else {
        nl_if_value_1_13 = 109;
    }
    const uint8_t nl_local_9 = nl_if_value_1_13;
fprintf(stderr, "R10 %s %ju\n", "first_selected", (uintmax_t)(nl_local_9));
    (void)nl_local_9;
    uint8_t nl_if_value_1_17;
    if (nl_local_8) {
        nl_if_value_1_17 = 101;
    } else {
        nl_if_value_1_17 = 109;
    }
    const uint8_t nl_local_10 = nl_if_value_1_17;
fprintf(stderr, "R10 %s %ju\n", "second_selected", (uintmax_t)(nl_local_10));
    (void)nl_local_10;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
