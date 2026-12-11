#include <inttypes.h>
#include <stdio.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static uint8_t nl_fn_11(const uint8_t nl_local_2);
static void nl_fn_10(const _Bool nl_local_1);
static void nl_fn_12(void);

static uint8_t nl_fn_11(const uint8_t nl_local_2)
{
    (void)nl_local_2;
    const uint8_t nl_local_3 = nl_local_2;
fprintf(stderr, "R10 %s %ju\n", "actual_helper_argument", (uintmax_t)(nl_local_3));
    (void)nl_local_3;
    return nl_local_3;
}

static void nl_fn_10(const _Bool nl_local_1)
{
    (void)nl_local_1;
    if (nl_local_1) {
        return;
    } else {
    }
    const uint8_t nl_actual_7_0 = 74;
    const uint8_t nl_call_7 = nl_fn_11(nl_actual_7_0);
    const uint8_t nl_local_4 = nl_call_7;
fprintf(stderr, "R10 %s %ju\n", "continuation_result", (uintmax_t)(nl_local_4));
    (void)nl_local_4;
    return;
}

static void nl_fn_12(void)
{
    const _Bool nl_binary_5 = ((size_t)UINTMAX_C(2)) < ((size_t)UINTMAX_C(3));
    const _Bool nl_actual_2_0 = nl_binary_5;
    nl_fn_10(nl_actual_2_0);
    const _Bool nl_binary_9 = ((size_t)UINTMAX_C(2)) < ((size_t)UINTMAX_C(3));
    const _Bool nl_local_5 = nl_binary_9;
fprintf(stderr, "R10 %s %ju\n", "early_caller_resumed", (uintmax_t)(nl_local_5));
    (void)nl_local_5;
    const _Bool nl_binary_15 = ((size_t)UINTMAX_C(3)) < ((size_t)UINTMAX_C(2));
    const _Bool nl_actual_12_0 = nl_binary_15;
    nl_fn_10(nl_actual_12_0);
    const _Bool nl_binary_19 = ((size_t)UINTMAX_C(2)) < ((size_t)UINTMAX_C(3));
    const _Bool nl_local_10 = nl_binary_19;
fprintf(stderr, "R10 %s %ju\n", "normal_caller_resumed", (uintmax_t)(nl_local_10));
    (void)nl_local_10;
    return;
}

int main(void)
{
    nl_fn_12();
    return 0;
}
