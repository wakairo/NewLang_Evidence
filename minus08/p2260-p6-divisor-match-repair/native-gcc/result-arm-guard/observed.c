#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

typedef struct { uint8_t tag; size_t ok; uint8_t err; } nl_type_10;
static size_t nl_fn_11(const nl_type_10 nl_local_2, const size_t nl_local_3);
static void nl_fn_10(void);

static size_t nl_fn_11(const nl_type_10 nl_local_2, const size_t nl_local_3)
{
    (void)nl_local_2;
    (void)nl_local_3;
    const size_t nl_local_4 = ((size_t)UINTMAX_C(0));
    (void)nl_local_4;
    const size_t nl_local_5 = nl_local_3;
    (void)nl_local_5;
    const _Bool nl_binary_10 = nl_local_3 == nl_local_4;
    if (nl_binary_10) {
        return ((size_t)UINTMAX_C(17));
    } else {
    }
    const nl_type_10 nl_matched_1_16 = nl_local_2;
    size_t nl_match_value_1_16;
    if (nl_matched_1_16.tag == 2) {
        const uint8_t nl_local_6 = nl_matched_1_16.err;
        (void)nl_local_6;
        nl_match_value_1_16 = ((size_t)UINTMAX_C(23));
    } else {
        const size_t nl_local_6 = nl_matched_1_16.ok;
        (void)nl_local_6;
        const size_t nl_left_5 = nl_local_6;
        size_t nl_block_result_3;
        {
            nl_block_result_3 = nl_local_5;
        }
        const size_t nl_binary_5 = nl_left_5 % nl_block_result_3;
        nl_match_value_1_16 = nl_binary_5;
    }
    return nl_match_value_1_16;
}

static void nl_fn_10(void)
{
    nl_type_10 nl_result_3 = {.tag = 1, .ok = ((size_t)UINTMAX_C(29))};
    const nl_type_10 nl_local_1 = nl_result_3;
    (void)nl_local_1;
    const nl_type_10 nl_actual_6_0 = nl_local_1;
    const size_t nl_actual_6_1 = ((size_t)UINTMAX_C(6));
    const size_t nl_call_6 = nl_fn_11(nl_actual_6_0, nl_actual_6_1);
    const size_t nl_local_6 = nl_call_6;
    if (nl_local_6 != 5) abort();
    (void)nl_local_6;
    const nl_type_10 nl_actual_11_0 = nl_local_1;
    const size_t nl_actual_11_1 = ((size_t)UINTMAX_C(0));
    const size_t nl_call_11 = nl_fn_11(nl_actual_11_0, nl_actual_11_1);
    const size_t nl_local_11 = nl_call_11;
    if (nl_local_11 != 17) abort();
    (void)nl_local_11;
    nl_type_10 nl_result_18 = {.tag = 2, .err = 13};
    const nl_type_10 nl_actual_16_0 = nl_result_18;
    const size_t nl_actual_16_1 = ((size_t)UINTMAX_C(6));
    const size_t nl_call_16 = nl_fn_11(nl_actual_16_0, nl_actual_16_1);
    const size_t nl_local_16 = nl_call_16;
    if (nl_local_16 != 23) abort();
    (void)nl_local_16;
    (void)nl_local_6;
    (void)nl_local_11;
    (void)nl_local_16;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
