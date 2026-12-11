#include <inttypes.h>
#include <stdio.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static uint8_t nl_fn_11(const _Bool nl_local_3);
static uint8_t nl_fn_12(const uint8_t nl_local_4);
static void nl_fn_10(void);

static uint8_t nl_fn_11(const _Bool nl_local_3)
{
    (void)nl_local_3;
    uint8_t nl_if_value_1_3;
    if (nl_local_3) {
        const uint8_t nl_local_4 = 17;
fprintf(stderr, "R10 %s %ju\n", "then_value", (uintmax_t)(nl_local_4));
        (void)nl_local_4;
        nl_if_value_1_3 = nl_local_4;
    } else {
        const uint8_t nl_local_4 = 29;
fprintf(stderr, "R10 %s %ju\n", "else_value", (uintmax_t)(nl_local_4));
        (void)nl_local_4;
        nl_if_value_1_3 = nl_local_4;
    }
    return nl_if_value_1_3;
}

static uint8_t nl_fn_12(const uint8_t nl_local_4)
{
    (void)nl_local_4;
    return nl_local_4;
}

static void nl_fn_10(void)
{
    const _Bool nl_binary_4 = ((size_t)UINTMAX_C(2)) < ((size_t)UINTMAX_C(3));
    const _Bool nl_local_1 = nl_binary_4;
    (void)nl_local_1;
    const _Bool nl_binary_9 = ((size_t)UINTMAX_C(3)) < ((size_t)UINTMAX_C(2));
    const _Bool nl_local_2 = nl_binary_9;
    (void)nl_local_2;
    const _Bool nl_actual_13_0 = nl_local_1;
    const uint8_t nl_call_13 = nl_fn_11(nl_actual_13_0);
    const uint8_t nl_actual_12_0 = nl_call_13;
    const uint8_t nl_call_12 = nl_fn_12(nl_actual_12_0);
    const uint8_t nl_local_5 = nl_call_12;
fprintf(stderr, "R10 %s %ju\n", "first_result", (uintmax_t)(nl_local_5));
    (void)nl_local_5;
    const _Bool nl_actual_18_0 = nl_local_2;
    const uint8_t nl_call_18 = nl_fn_11(nl_actual_18_0);
    const uint8_t nl_actual_17_0 = nl_call_18;
    const uint8_t nl_call_17 = nl_fn_12(nl_actual_17_0);
    const uint8_t nl_local_8 = nl_call_17;
fprintf(stderr, "R10 %s %ju\n", "second_result", (uintmax_t)(nl_local_8));
    (void)nl_local_8;
    const _Bool nl_actual_23_0 = nl_local_1;
    const uint8_t nl_call_23 = nl_fn_11(nl_actual_23_0);
    const uint8_t nl_actual_22_0 = nl_call_23;
    const uint8_t nl_call_22 = nl_fn_12(nl_actual_22_0);
    const uint8_t nl_local_11 = nl_call_22;
fprintf(stderr, "R10 %s %ju\n", "third_result", (uintmax_t)(nl_local_11));
    (void)nl_local_11;
    const _Bool nl_local_12 = nl_local_1;
fprintf(stderr, "R10 %s %ju\n", "after_up", (uintmax_t)(nl_local_12));
    (void)nl_local_12;
    const _Bool nl_local_13 = nl_local_2;
fprintf(stderr, "R10 %s %ju\n", "after_down", (uintmax_t)(nl_local_13));
    (void)nl_local_13;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
