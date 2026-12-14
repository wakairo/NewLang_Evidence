#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

typedef struct { uint8_t tag; size_t ok; uint8_t err; } nl_type_10;
static size_t nl_fn_11(const nl_type_10 nl_local_4, const _Bool nl_local_5);
static void nl_fn_10(void);

static size_t nl_fn_11(const nl_type_10 nl_local_4, const _Bool nl_local_5)
{
    (void)nl_local_4;
    (void)nl_local_5;
    const nl_type_10 nl_matched_1_3 = nl_local_4;
    size_t nl_match_value_1_3;
    if (nl_matched_1_3.tag == 1) {
        const size_t nl_local_6 = nl_matched_1_3.ok;
        (void)nl_local_6;
        const size_t nl_binary_4 = nl_local_6 / ((size_t)UINTMAX_C(6));
        const size_t nl_local_7 = nl_binary_4;
        (void)nl_local_7;
        const size_t nl_binary_9 = nl_local_6 % ((size_t)UINTMAX_C(6));
        const size_t nl_local_8 = nl_binary_9;
        (void)nl_local_8;
        size_t nl_if_value_2_13;
        if (nl_local_5) {
            nl_if_value_2_13 = nl_local_8;
        } else {
            nl_if_value_2_13 = nl_local_7;
        }
        nl_match_value_1_3 = nl_if_value_2_13;
    } else {
        const uint8_t nl_local_6 = nl_matched_1_3.err;
        (void)nl_local_6;
        nl_match_value_1_3 = ((size_t)UINTMAX_C(17));
    }
    return nl_match_value_1_3;
}

static void nl_fn_10(void)
{
    const _Bool nl_binary_4 = ((size_t)UINTMAX_C(1)) < ((size_t)UINTMAX_C(2));
    const _Bool nl_local_1 = nl_binary_4;
    (void)nl_local_1;
    const _Bool nl_binary_9 = ((size_t)UINTMAX_C(2)) < ((size_t)UINTMAX_C(1));
    const _Bool nl_local_2 = nl_binary_9;
    (void)nl_local_2;
    nl_type_10 nl_result_13 = {.tag = 1, .ok = ((size_t)UINTMAX_C(29))};
    const nl_type_10 nl_local_3 = nl_result_13;
    (void)nl_local_3;
    const nl_type_10 nl_actual_16_0 = nl_local_3;
    const _Bool nl_actual_16_1 = nl_local_2;
    const size_t nl_call_16 = nl_fn_11(nl_actual_16_0, nl_actual_16_1);
    const size_t nl_local_6 = nl_call_16;
    if (nl_local_6 != 4) abort();
    (void)nl_local_6;
    const nl_type_10 nl_actual_21_0 = nl_local_3;
    const _Bool nl_actual_21_1 = nl_local_1;
    const size_t nl_call_21 = nl_fn_11(nl_actual_21_0, nl_actual_21_1);
    const size_t nl_local_9 = nl_call_21;
    if (nl_local_9 != 5) abort();
    (void)nl_local_9;
    nl_type_10 nl_result_28 = {.tag = 2, .err = 13};
    const nl_type_10 nl_actual_26_0 = nl_result_28;
    const _Bool nl_actual_26_1 = nl_local_2;
    const size_t nl_call_26 = nl_fn_11(nl_actual_26_0, nl_actual_26_1);
    const size_t nl_local_12 = nl_call_26;
    if (nl_local_12 != 17) abort();
    (void)nl_local_12;
    (void)nl_local_6;
    (void)nl_local_9;
    (void)nl_local_12;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
