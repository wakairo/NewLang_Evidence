#include <inttypes.h>
#include <stdio.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static _Bool nl_fn_11(const _Bool nl_local_3, const size_t nl_local_4, const size_t nl_local_5);
static void nl_fn_10(void);

static _Bool nl_fn_11(const _Bool nl_local_3, const size_t nl_local_4, const size_t nl_local_5)
{
    (void)nl_local_3;
    (void)nl_local_4;
    (void)nl_local_5;
    _Bool nl_if_value_1_3;
    if (nl_local_3) {
        const _Bool nl_binary_4 = nl_local_4 < nl_local_5;
        const _Bool nl_local_6 = nl_binary_4;
fprintf(stderr, "R10 %s %ju\n", "calculated_bit", (uintmax_t)(nl_local_6));
        (void)nl_local_6;
        nl_if_value_1_3 = nl_local_6;
    } else {
        const _Bool nl_binary_4 = ((size_t)UINTMAX_C(3)) < ((size_t)UINTMAX_C(2));
        const _Bool nl_local_6 = nl_binary_4;
fprintf(stderr, "R10 %s %ju\n", "withheld_bit", (uintmax_t)(nl_local_6));
        (void)nl_local_6;
        nl_if_value_1_3 = nl_local_6;
    }
    return nl_if_value_1_3;
}

static void nl_fn_10(void)
{
    const size_t nl_local_1 = ((size_t)UINTMAX_C(2));
    (void)nl_local_1;
    const size_t nl_local_2 = ((size_t)UINTMAX_C(3));
    (void)nl_local_2;
    const _Bool nl_binary_11 = ((size_t)UINTMAX_C(2)) < ((size_t)UINTMAX_C(3));
    const _Bool nl_actual_8_0 = nl_binary_11;
    const size_t nl_actual_8_1 = nl_local_1;
    const size_t nl_actual_8_2 = nl_local_2;
    const _Bool nl_call_8 = nl_fn_11(nl_actual_8_0, nl_actual_8_1, nl_actual_8_2);
    const _Bool nl_local_6 = nl_call_8;
fprintf(stderr, "R10 %s %ju\n", "named_bit", (uintmax_t)(nl_local_6));
    (void)nl_local_6;
    const _Bool nl_binary_19 = ((size_t)UINTMAX_C(2)) < ((size_t)UINTMAX_C(3));
    const _Bool nl_actual_16_0 = nl_binary_19;
    const size_t nl_actual_16_1 = ((size_t)UINTMAX_C(2));
    const size_t nl_actual_16_2 = ((size_t)UINTMAX_C(3));
    const _Bool nl_call_16 = nl_fn_11(nl_actual_16_0, nl_actual_16_1, nl_actual_16_2);
    const _Bool nl_local_10 = nl_call_16;
fprintf(stderr, "R10 %s %ju\n", "inline_bit", (uintmax_t)(nl_local_10));
    (void)nl_local_10;
    const _Bool nl_binary_27 = ((size_t)UINTMAX_C(3)) < ((size_t)UINTMAX_C(2));
    const _Bool nl_actual_24_0 = nl_binary_27;
    const size_t nl_actual_24_1 = ((size_t)UINTMAX_C(2));
    const size_t nl_actual_24_2 = ((size_t)UINTMAX_C(3));
    const _Bool nl_call_24 = nl_fn_11(nl_actual_24_0, nl_actual_24_1, nl_actual_24_2);
    const _Bool nl_local_14 = nl_call_24;
fprintf(stderr, "R10 %s %ju\n", "absent_bit", (uintmax_t)(nl_local_14));
    (void)nl_local_14;
    uint8_t nl_if_value_1_33;
    if (nl_local_6) {
        nl_if_value_1_33 = 41;
    } else {
        nl_if_value_1_33 = 53;
    }
    const uint8_t nl_local_15 = nl_if_value_1_33;
fprintf(stderr, "R10 %s %ju\n", "chosen_named", (uintmax_t)(nl_local_15));
    (void)nl_local_15;
    uint8_t nl_if_value_1_37;
    if (nl_local_10) {
        nl_if_value_1_37 = 41;
    } else {
        nl_if_value_1_37 = 53;
    }
    const uint8_t nl_local_16 = nl_if_value_1_37;
fprintf(stderr, "R10 %s %ju\n", "chosen_inline", (uintmax_t)(nl_local_16));
    (void)nl_local_16;
    uint8_t nl_if_value_1_41;
    if (nl_local_14) {
        nl_if_value_1_41 = 41;
    } else {
        nl_if_value_1_41 = 53;
    }
    const uint8_t nl_local_17 = nl_if_value_1_41;
fprintf(stderr, "R10 %s %ju\n", "chosen_absent", (uintmax_t)(nl_local_17));
    (void)nl_local_17;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
