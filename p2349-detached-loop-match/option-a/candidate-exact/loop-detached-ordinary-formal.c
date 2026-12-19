#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

typedef struct { uint8_t tag; union { uint8_t variant_1; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_1) == 1 && sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1, "NewLang payload target layout");
static uint8_t nl_fn_11(const nl_type_10 nl_local_1, const size_t nl_local_2, const uint8_t nl_local_3);
static void nl_fn_10(void);

static uint8_t nl_fn_11(const nl_type_10 nl_local_1, const size_t nl_local_2, const uint8_t nl_local_3)
{
    (void)nl_local_1;
    (void)nl_local_2;
    (void)nl_local_3;
    uint8_t nl_loop_value_4;
    size_t nl_loop_carry_4 = nl_local_2;
    uint8_t nl_loop_carry_4_1 = nl_local_3;
    for (;;) {
        const size_t nl_local_4 = nl_loop_carry_4;
        (void)nl_local_4;
        const uint8_t nl_local_5 = nl_loop_carry_4_1;
        (void)nl_local_5;
        const _Bool nl_binary_4 = nl_local_4 < ((size_t)UINTMAX_C(1));
        nl_type_10 nl_if_value_2_5;
        if (nl_binary_4) {
            nl_type_10 nl_result_2 = {.tag = 2};
            nl_if_value_2_5 = nl_result_2;
        } else {
            nl_if_value_2_5 = nl_local_1;
        }
        const nl_type_10 nl_local_6 = nl_if_value_2_5;
        (void)nl_local_6;
        const nl_type_10 nl_local_7 = nl_local_6;
        (void)nl_local_7;
        const nl_type_10 nl_matched_2_12 = nl_local_7;
        uint8_t nl_match_value_2_12;
        switch (nl_matched_2_12.tag) {
        case 1: {
            const uint8_t nl_local_8 = nl_matched_2_12.variant_1;
            (void)nl_local_8;
            nl_match_value_2_12 = nl_local_8;
            break;
        }
        case 2: {
            nl_match_value_2_12 = nl_local_5;
            break;
        }
        default: abort();
        }
        const uint8_t nl_local_8 = nl_match_value_2_12;
        (void)nl_local_8;
        const _Bool nl_binary_17 = nl_local_4 < ((size_t)UINTMAX_C(1));
        if (nl_binary_17) {
            const size_t nl_int_4_0 = nl_local_4;
            const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
            const size_t nl_loop_next_6_0 = nl_binary_4;
            const uint8_t nl_loop_next_6_1 = 211;
            nl_loop_carry_4 = nl_loop_next_6_0;
            nl_loop_carry_4_1 = nl_loop_next_6_1;
            continue;
        } else {
            nl_loop_value_4 = nl_local_8;
            break;
        }
    }
    return nl_loop_value_4;
}

static void nl_fn_10(void)
{
    nl_type_10 nl_result_4 = {.tag = 1, .variant_1 = 73};
    const nl_type_10 nl_actual_2_0 = nl_result_4;
    const size_t nl_actual_2_1 = ((size_t)UINTMAX_C(0));
    const uint8_t nl_actual_2_2 = 52;
    const uint8_t nl_call_2 = nl_fn_11(nl_actual_2_0, nl_actual_2_1, nl_actual_2_2);
    const uint8_t nl_local_4 = nl_call_2;
    (void)nl_local_4;
    nl_type_10 nl_result_10 = {.tag = 2};
    const nl_type_10 nl_actual_9_0 = nl_result_10;
    const size_t nl_actual_9_1 = ((size_t)UINTMAX_C(0));
    const uint8_t nl_actual_9_2 = 52;
    const uint8_t nl_call_9 = nl_fn_11(nl_actual_9_0, nl_actual_9_1, nl_actual_9_2);
    const uint8_t nl_local_8 = nl_call_9;
    (void)nl_local_8;
    const uint8_t nl_int_17_0 = nl_local_4;
    const uint8_t nl_int_17_1 = 73;
    const _Bool nl_binary_17 = (_Bool)((uintmax_t)nl_int_17_0 == (uintmax_t)nl_int_17_1);
    if (!(nl_binary_17)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_22_0 = nl_local_8;
    const uint8_t nl_int_22_1 = 211;
    const _Bool nl_binary_22 = (_Bool)((uintmax_t)nl_int_22_0 == (uintmax_t)nl_int_22_1);
    if (!(nl_binary_22)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
