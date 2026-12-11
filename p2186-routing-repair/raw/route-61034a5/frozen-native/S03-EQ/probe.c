#include <inttypes.h>
#include <stdio.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static _Bool nl_fn_11(const size_t nl_local_3, const size_t nl_local_4);
static uint8_t nl_fn_12(const _Bool nl_local_15);
static void nl_fn_10(void);

static _Bool nl_fn_11(const size_t nl_local_3, const size_t nl_local_4)
{
    (void)nl_local_3;
    (void)nl_local_4;
    const _Bool nl_binary_4 = nl_local_3 == nl_local_4;
    const _Bool nl_local_5 = nl_binary_4;
fprintf(stderr, "R10 %s %ju\n", "relation_value", (uintmax_t)(nl_local_5));
    (void)nl_local_5;
    return nl_local_5;
}

static uint8_t nl_fn_12(const _Bool nl_local_15)
{
    (void)nl_local_15;
    uint8_t nl_if_value_1_3;
    if (nl_local_15) {
        const uint8_t nl_local_16 = 41;
fprintf(stderr, "R10 %s %ju\n", "selected_true", (uintmax_t)(nl_local_16));
        (void)nl_local_16;
        nl_if_value_1_3 = nl_local_16;
    } else {
        const uint8_t nl_local_16 = 53;
fprintf(stderr, "R10 %s %ju\n", "selected_false", (uintmax_t)(nl_local_16));
        (void)nl_local_16;
        nl_if_value_1_3 = nl_local_16;
    }
    return nl_if_value_1_3;
}

static void nl_fn_10(void)
{
    const size_t nl_local_1 = ((size_t)UINTMAX_C(2));
    (void)nl_local_1;
    const size_t nl_local_2 = ((size_t)UINTMAX_C(3));
    (void)nl_local_2;
    const size_t nl_actual_8_0 = nl_local_1;
    const size_t nl_actual_8_1 = nl_local_2;
    const _Bool nl_call_8 = nl_fn_11(nl_actual_8_0, nl_actual_8_1);
    const _Bool nl_local_6 = nl_call_8;
fprintf(stderr, "R10 %s %ju\n", "ascending", (uintmax_t)(nl_local_6));
    (void)nl_local_6;
    const size_t nl_actual_13_0 = nl_local_2;
    const size_t nl_actual_13_1 = nl_local_1;
    const _Bool nl_call_13 = nl_fn_11(nl_actual_13_0, nl_actual_13_1);
    const _Bool nl_local_10 = nl_call_13;
fprintf(stderr, "R10 %s %ju\n", "descending", (uintmax_t)(nl_local_10));
    (void)nl_local_10;
    const size_t nl_actual_18_0 = nl_local_1;
    const size_t nl_actual_18_1 = nl_local_1;
    const _Bool nl_call_18 = nl_fn_11(nl_actual_18_0, nl_actual_18_1);
    const _Bool nl_local_14 = nl_call_18;
fprintf(stderr, "R10 %s %ju\n", "coincident", (uintmax_t)(nl_local_14));
    (void)nl_local_14;
    const _Bool nl_actual_23_0 = nl_local_6;
    const uint8_t nl_call_23 = nl_fn_12(nl_actual_23_0);
    const uint8_t nl_local_16 = nl_call_23;
fprintf(stderr, "R10 %s %ju\n", "result_ascending", (uintmax_t)(nl_local_16));
    (void)nl_local_16;
    const _Bool nl_actual_27_0 = nl_local_10;
    const uint8_t nl_call_27 = nl_fn_12(nl_actual_27_0);
    const uint8_t nl_local_18 = nl_call_27;
fprintf(stderr, "R10 %s %ju\n", "result_descending", (uintmax_t)(nl_local_18));
    (void)nl_local_18;
    const _Bool nl_actual_31_0 = nl_local_14;
    const uint8_t nl_call_31 = nl_fn_12(nl_actual_31_0);
    const uint8_t nl_local_20 = nl_call_31;
fprintf(stderr, "R10 %s %ju\n", "result_coincident", (uintmax_t)(nl_local_20));
    (void)nl_local_20;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
