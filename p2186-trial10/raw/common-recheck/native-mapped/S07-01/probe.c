#include <inttypes.h>
#include <stdio.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static _Bool nl_fn_11(const size_t nl_local_3, const size_t nl_local_4);
static void nl_fn_10(void);

static _Bool nl_fn_11(const size_t nl_local_3, const size_t nl_local_4)
{
    (void)nl_local_3;
    (void)nl_local_4;
    const _Bool nl_binary_4 = nl_local_3 == nl_local_4;
    const _Bool nl_local_5 = nl_binary_4;
fprintf(stderr, "R10 %s %ju\n", "actual_bit", (uintmax_t)(nl_local_5));
    (void)nl_local_5;
    return nl_local_5;
}

static void nl_fn_10(void)
{
    const size_t nl_local_1 = ((size_t)UINTMAX_C(2));
    (void)nl_local_1;
    const size_t nl_local_2 = ((size_t)UINTMAX_C(3));
    (void)nl_local_2;
    const size_t nl_actual_8_0 = nl_local_1;
    const size_t nl_actual_8_1 = nl_local_1;
    const _Bool nl_call_8 = nl_fn_11(nl_actual_8_0, nl_actual_8_1);
    const _Bool nl_local_6 = nl_call_8;
fprintf(stderr, "R10 %s %ju\n", "first_result", (uintmax_t)(nl_local_6));
    (void)nl_local_6;
    const size_t nl_actual_13_0 = nl_local_1;
    const size_t nl_actual_13_1 = nl_local_2;
    const _Bool nl_call_13 = nl_fn_11(nl_actual_13_0, nl_actual_13_1);
    const _Bool nl_local_10 = nl_call_13;
fprintf(stderr, "R10 %s %ju\n", "second_result", (uintmax_t)(nl_local_10));
    (void)nl_local_10;
    uint8_t nl_if_value_1_19;
    if (nl_local_6) {
        nl_if_value_1_19 = 101;
    } else {
        nl_if_value_1_19 = 109;
    }
    const uint8_t nl_local_11 = nl_if_value_1_19;
fprintf(stderr, "R10 %s %ju\n", "first_selected", (uintmax_t)(nl_local_11));
    (void)nl_local_11;
    uint8_t nl_if_value_1_23;
    if (nl_local_10) {
        nl_if_value_1_23 = 101;
    } else {
        nl_if_value_1_23 = 109;
    }
    const uint8_t nl_local_12 = nl_if_value_1_23;
fprintf(stderr, "R10 %s %ju\n", "second_selected", (uintmax_t)(nl_local_12));
    (void)nl_local_12;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
