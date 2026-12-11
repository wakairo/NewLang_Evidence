#include <inttypes.h>
#include <stdio.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static uint8_t nl_fn_10(const _Bool nl_local_1, const _Bool nl_local_2);
static void nl_fn_11(void);

static uint8_t nl_fn_10(const _Bool nl_local_1, const _Bool nl_local_2)
{
    (void)nl_local_1;
    (void)nl_local_2;
    if (nl_local_1) {
        if (nl_local_2) {
            const uint8_t nl_local_3 = 68;
fprintf(stderr, "R10 %s %ju\n", "both_true", (uintmax_t)(nl_local_3));
            (void)nl_local_3;
            return nl_local_3;
        } else {
            const uint8_t nl_local_3 = 38;
fprintf(stderr, "R10 %s %ju\n", "outer_only", (uintmax_t)(nl_local_3));
            (void)nl_local_3;
            return nl_local_3;
        }
    } else {
        const uint8_t nl_local_3 = 24;
fprintf(stderr, "R10 %s %ju\n", "outer_false", (uintmax_t)(nl_local_3));
        (void)nl_local_3;
        return nl_local_3;
    }
}

static void nl_fn_11(void)
{
    const _Bool nl_binary_5 = ((size_t)UINTMAX_C(2)) < ((size_t)UINTMAX_C(3));
    const _Bool nl_actual_2_0 = nl_binary_5;
    const _Bool nl_binary_8 = ((size_t)UINTMAX_C(2)) < ((size_t)UINTMAX_C(3));
    const _Bool nl_actual_2_1 = nl_binary_8;
    const uint8_t nl_call_2 = nl_fn_10(nl_actual_2_0, nl_actual_2_1);
    const uint8_t nl_local_3 = nl_call_2;
fprintf(stderr, "R10 %s %ju\n", "both_result", (uintmax_t)(nl_local_3));
    (void)nl_local_3;
    const _Bool nl_binary_14 = ((size_t)UINTMAX_C(2)) < ((size_t)UINTMAX_C(3));
    const _Bool nl_actual_11_0 = nl_binary_14;
    const _Bool nl_binary_17 = ((size_t)UINTMAX_C(3)) < ((size_t)UINTMAX_C(2));
    const _Bool nl_actual_11_1 = nl_binary_17;
    const uint8_t nl_call_11 = nl_fn_10(nl_actual_11_0, nl_actual_11_1);
    const uint8_t nl_local_6 = nl_call_11;
fprintf(stderr, "R10 %s %ju\n", "outer_result", (uintmax_t)(nl_local_6));
    (void)nl_local_6;
    const _Bool nl_binary_23 = ((size_t)UINTMAX_C(3)) < ((size_t)UINTMAX_C(2));
    const _Bool nl_actual_20_0 = nl_binary_23;
    const _Bool nl_binary_26 = ((size_t)UINTMAX_C(2)) < ((size_t)UINTMAX_C(3));
    const _Bool nl_actual_20_1 = nl_binary_26;
    const uint8_t nl_call_20 = nl_fn_10(nl_actual_20_0, nl_actual_20_1);
    const uint8_t nl_local_9 = nl_call_20;
fprintf(stderr, "R10 %s %ju\n", "neither_result", (uintmax_t)(nl_local_9));
    (void)nl_local_9;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
