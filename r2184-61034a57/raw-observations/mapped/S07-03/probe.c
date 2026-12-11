#include <inttypes.h>
#include <stdio.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static _Bool nl_fn_11(const _Bool nl_local_3, const _Bool nl_local_4);
static void nl_fn_10(void);

static _Bool nl_fn_11(const _Bool nl_local_3, const _Bool nl_local_4)
{
    (void)nl_local_3;
    (void)nl_local_4;
    const _Bool nl_local_5 = nl_local_3;
fprintf(stderr, "R10 %s %ju\n", "actual_left", (uintmax_t)(nl_local_5));
    (void)nl_local_5;
    const _Bool nl_local_6 = nl_local_4;
fprintf(stderr, "R10 %s %ju\n", "actual_right", (uintmax_t)(nl_local_6));
    (void)nl_local_6;
    const _Bool nl_binary_10 = ((size_t)UINTMAX_C(17)) < ((size_t)UINTMAX_C(3));
    const _Bool nl_local_7 = nl_binary_10;
fprintf(stderr, "R10 %s %ju\n", "actual_bit", (uintmax_t)(nl_local_7));
    (void)nl_local_7;
    return nl_local_7;
}

static void nl_fn_10(void)
{
    const _Bool nl_binary_4 = ((size_t)UINTMAX_C(2)) < ((size_t)UINTMAX_C(3));
    const _Bool nl_local_1 = nl_binary_4;
    (void)nl_local_1;
    const _Bool nl_binary_9 = ((size_t)UINTMAX_C(3)) < ((size_t)UINTMAX_C(2));
    const _Bool nl_local_2 = nl_binary_9;
    (void)nl_local_2;
    const _Bool nl_actual_12_0 = nl_local_1;
    const _Bool nl_actual_12_1 = nl_local_2;
    const _Bool nl_call_12 = nl_fn_11(nl_actual_12_0, nl_actual_12_1);
    const _Bool nl_local_8 = nl_call_12;
fprintf(stderr, "R10 %s %ju\n", "first_result", (uintmax_t)(nl_local_8));
    (void)nl_local_8;
    const _Bool nl_actual_17_0 = nl_local_2;
    const _Bool nl_actual_17_1 = nl_local_1;
    const _Bool nl_call_17 = nl_fn_11(nl_actual_17_0, nl_actual_17_1);
    const _Bool nl_local_14 = nl_call_17;
fprintf(stderr, "R10 %s %ju\n", "second_result", (uintmax_t)(nl_local_14));
    (void)nl_local_14;
    uint8_t nl_if_value_1_23;
    if (nl_local_8) {
        nl_if_value_1_23 = 101;
    } else {
        nl_if_value_1_23 = 109;
    }
    const uint8_t nl_local_15 = nl_if_value_1_23;
fprintf(stderr, "R10 %s %ju\n", "first_selected", (uintmax_t)(nl_local_15));
    (void)nl_local_15;
    uint8_t nl_if_value_1_27;
    if (nl_local_14) {
        nl_if_value_1_27 = 101;
    } else {
        nl_if_value_1_27 = 109;
    }
    const uint8_t nl_local_16 = nl_if_value_1_27;
fprintf(stderr, "R10 %s %ju\n", "second_selected", (uintmax_t)(nl_local_16));
    (void)nl_local_16;
    const _Bool nl_local_17 = nl_local_1;
fprintf(stderr, "R10 %s %ju\n", "after_left", (uintmax_t)(nl_local_17));
    (void)nl_local_17;
    const _Bool nl_local_18 = nl_local_2;
fprintf(stderr, "R10 %s %ju\n", "after_right", (uintmax_t)(nl_local_18));
    (void)nl_local_18;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
