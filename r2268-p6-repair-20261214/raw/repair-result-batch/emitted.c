#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

typedef struct { uint8_t tag; size_t ok; size_t err; } nl_type_10;
static size_t nl_fn_12(const size_t nl_local_6, const nl_type_10 nl_local_7, const _Bool nl_local_8);
static uint8_t nl_fn_11(void);
static void nl_fn_10(void);

static size_t nl_fn_12(const size_t nl_local_6, const nl_type_10 nl_local_7, const _Bool nl_local_8)
{
    (void)nl_local_6;
    (void)nl_local_7;
    (void)nl_local_8;
    const nl_type_10 nl_local_9 = nl_local_7;
    (void)nl_local_9;
    const nl_type_10 nl_matched_1_6 = nl_local_9;
    size_t nl_match_value_1_6;
    if (nl_matched_1_6.tag == 1) {
        const size_t nl_local_10 = nl_matched_1_6.ok;
        (void)nl_local_10;
        const _Bool nl_binary_4 = nl_local_10 == ((size_t)UINTMAX_C(0));
        size_t nl_if_value_2_5;
        if (nl_binary_4) {
            nl_if_value_2_5 = ((size_t)UINTMAX_C(0));
        } else {
            size_t nl_block_result_2;
            {
                const size_t nl_local_11 = nl_local_10;
                (void)nl_local_11;
                nl_block_result_2 = nl_local_11;
            }
            const size_t nl_local_12 = nl_block_result_2;
            (void)nl_local_12;
            size_t nl_if_value_3_10;
            if (nl_local_8) {
                const size_t nl_binary_4 = nl_local_6 / nl_local_12;
                nl_if_value_3_10 = nl_binary_4;
            } else {
                const size_t nl_binary_4 = nl_local_6 % nl_local_12;
                nl_if_value_3_10 = nl_binary_4;
            }
            nl_if_value_2_5 = nl_if_value_3_10;
        }
        nl_match_value_1_6 = nl_if_value_2_5;
    } else {
        const size_t nl_local_10 = nl_matched_1_6.err;
        (void)nl_local_10;
        nl_match_value_1_6 = nl_local_10;
    }
    return nl_match_value_1_6;
}

static uint8_t nl_fn_11(void)
{
    const _Bool nl_binary_4 = ((size_t)UINTMAX_C(2)) == ((size_t)UINTMAX_C(2));
    const _Bool nl_local_1 = nl_binary_4;
    (void)nl_local_1;
    const _Bool nl_binary_9 = ((size_t)UINTMAX_C(2)) == ((size_t)UINTMAX_C(3));
    const _Bool nl_local_2 = nl_binary_9;
    (void)nl_local_2;
    nl_type_10 nl_result_13 = {.tag = 1, .ok = ((size_t)UINTMAX_C(11))};
    const nl_type_10 nl_local_3 = nl_result_13;
    (void)nl_local_3;
    nl_type_10 nl_result_17 = {.tag = 1, .ok = ((size_t)UINTMAX_C(0))};
    const nl_type_10 nl_local_4 = nl_result_17;
    (void)nl_local_4;
    nl_type_10 nl_result_21 = {.tag = 2, .err = ((size_t)UINTMAX_C(71))};
    const nl_type_10 nl_local_5 = nl_result_21;
    (void)nl_local_5;
    const size_t nl_actual_24_0 = ((size_t)UINTMAX_C(54));
    const nl_type_10 nl_actual_24_1 = nl_local_3;
    const _Bool nl_actual_24_2 = nl_local_1;
    const size_t nl_call_24 = nl_fn_12(nl_actual_24_0, nl_actual_24_1, nl_actual_24_2);
    const size_t nl_local_10 = nl_call_24;
    (void)nl_local_10;
    const size_t nl_actual_30_0 = ((size_t)UINTMAX_C(54));
    const nl_type_10 nl_actual_30_1 = nl_local_3;
    const _Bool nl_actual_30_2 = nl_local_2;
    const size_t nl_call_30 = nl_fn_12(nl_actual_30_0, nl_actual_30_1, nl_actual_30_2);
    const size_t nl_local_15 = nl_call_30;
    (void)nl_local_15;
    const size_t nl_actual_36_0 = ((size_t)UINTMAX_C(54));
    const nl_type_10 nl_actual_36_1 = nl_local_4;
    const _Bool nl_actual_36_2 = nl_local_2;
    const size_t nl_call_36 = nl_fn_12(nl_actual_36_0, nl_actual_36_1, nl_actual_36_2);
    const size_t nl_local_20 = nl_call_36;
    (void)nl_local_20;
    const size_t nl_actual_42_0 = ((size_t)UINTMAX_C(54));
    const nl_type_10 nl_actual_42_1 = nl_local_5;
    const _Bool nl_actual_42_2 = nl_local_1;
    const size_t nl_call_42 = nl_fn_12(nl_actual_42_0, nl_actual_42_1, nl_actual_42_2);
    const size_t nl_local_25 = nl_call_42;
    (void)nl_local_25;
    const _Bool nl_binary_50 = nl_local_10 == ((size_t)UINTMAX_C(4));
    uint8_t nl_if_value_1_51;
    if (nl_binary_50) {
        const _Bool nl_binary_4 = nl_local_15 == ((size_t)UINTMAX_C(10));
        uint8_t nl_if_value_2_5;
        if (nl_binary_4) {
            const _Bool nl_binary_4 = nl_local_20 == ((size_t)UINTMAX_C(0));
            uint8_t nl_if_value_3_5;
            if (nl_binary_4) {
                const _Bool nl_binary_4 = nl_local_25 == ((size_t)UINTMAX_C(71));
                uint8_t nl_if_value_4_5;
                if (nl_binary_4) {
                    nl_if_value_4_5 = 0;
                } else {
                    nl_if_value_4_5 = 4;
                }
                nl_if_value_3_5 = nl_if_value_4_5;
            } else {
                nl_if_value_3_5 = 3;
            }
            nl_if_value_2_5 = nl_if_value_3_5;
        } else {
            nl_if_value_2_5 = 2;
        }
        nl_if_value_1_51 = nl_if_value_2_5;
    } else {
        nl_if_value_1_51 = 1;
    }
    return nl_if_value_1_51;
}

static void nl_fn_10(void)
{
    const uint8_t nl_call_2 = nl_fn_11();
    (void)nl_call_2;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
