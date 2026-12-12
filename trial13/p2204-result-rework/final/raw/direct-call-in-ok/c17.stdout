#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

typedef struct { uint8_t tag; size_t ok; uint8_t err; } nl_type_10;
static nl_type_10 nl_fn_12(const _Bool nl_local_7, const size_t nl_local_8, const uint8_t nl_local_9);
static size_t nl_fn_13(const size_t nl_local_11);
static nl_type_10 nl_fn_10(const _Bool nl_local_4, const size_t nl_local_5, const uint8_t nl_local_6);
static void nl_fn_11(void);

static nl_type_10 nl_fn_12(const _Bool nl_local_7, const size_t nl_local_8, const uint8_t nl_local_9)
{
    (void)nl_local_7;
    (void)nl_local_8;
    (void)nl_local_9;
    nl_type_10 nl_if_value_1_3;
    if (nl_local_7) {
        nl_type_10 nl_result_3 = {.tag = 1, .ok = nl_local_8};
        nl_if_value_1_3 = nl_result_3;
    } else {
        nl_type_10 nl_result_3 = {.tag = 2, .err = nl_local_9};
        nl_if_value_1_3 = nl_result_3;
    }
    return nl_if_value_1_3;
}

static size_t nl_fn_13(const size_t nl_local_11)
{
    (void)nl_local_11;
    return nl_local_11;
}

static nl_type_10 nl_fn_10(const _Bool nl_local_4, const size_t nl_local_5, const uint8_t nl_local_6)
{
    (void)nl_local_4;
    (void)nl_local_5;
    (void)nl_local_6;
    const _Bool nl_actual_2_0 = nl_local_4;
    const size_t nl_actual_2_1 = nl_local_5;
    const uint8_t nl_actual_2_2 = nl_local_6;
    const nl_type_10 nl_call_2 = nl_fn_12(nl_actual_2_0, nl_actual_2_1, nl_actual_2_2);
    const nl_type_10 nl_matched_1_6 = nl_call_2;
    size_t nl_match_value_1_6;
    if (nl_matched_1_6.tag == 2) {
        const uint8_t nl_local_10 = nl_matched_1_6.err;
        (void)nl_local_10;
        const uint8_t nl_local_11 = nl_local_10;
        (void)nl_local_11;
        nl_type_10 nl_result_6 = {.tag = 2, .err = nl_local_11};
        return nl_result_6;
    } else {
        const size_t nl_local_10 = nl_matched_1_6.ok;
        (void)nl_local_10;
        const size_t nl_actual_2_0 = nl_local_10;
        const size_t nl_call_2 = nl_fn_13(nl_actual_2_0);
        nl_match_value_1_6 = nl_call_2;
    }
    const size_t nl_local_12 = nl_match_value_1_6;
    (void)nl_local_12;
    const size_t nl_actual_12_0 = nl_local_12;
    const size_t nl_call_12 = nl_fn_13(nl_actual_12_0);
    const size_t nl_local_14 = nl_call_12;
    (void)nl_local_14;
    nl_type_10 nl_result_17 = {.tag = 1, .ok = nl_local_14};
    return nl_result_17;
}

static void nl_fn_11(void)
{
    const _Bool nl_binary_4 = ((size_t)UINTMAX_C(1)) < ((size_t)UINTMAX_C(2));
    const _Bool nl_local_1 = nl_binary_4;
    (void)nl_local_1;
    const size_t nl_local_2 = ((size_t)UINTMAX_C(613));
    (void)nl_local_2;
    const uint8_t nl_local_3 = 47;
    (void)nl_local_3;
    const _Bool nl_actual_13_0 = nl_local_1;
    const size_t nl_actual_13_1 = nl_local_2;
    const uint8_t nl_actual_13_2 = nl_local_3;
    const nl_type_10 nl_call_13 = nl_fn_10(nl_actual_13_0, nl_actual_13_1, nl_actual_13_2);
    const nl_type_10 nl_local_15 = nl_call_13;
    (void)nl_local_15;
    const nl_type_10 nl_matched_1_20 = nl_local_15;
    if (nl_matched_1_20.tag == 2) {
        const uint8_t nl_local_16 = nl_matched_1_20.err;
        (void)nl_local_16;
        const uint8_t nl_local_17 = nl_local_16;
        (void)nl_local_17;
    } else {
        const size_t nl_local_16 = nl_matched_1_20.ok;
        (void)nl_local_16;
        const size_t nl_local_17 = nl_local_16;
        (void)nl_local_17;
    }
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
