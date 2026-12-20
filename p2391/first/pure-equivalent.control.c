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

typedef struct { uint8_t tag; union { uint8_t variant_2; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_2) == 1 && sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1, "NewLang payload target layout");
static uint8_t nl_fn_11(const uint8_t nl_local_3);
static uint8_t nl_fn_10(const uint8_t nl_local_1);
static void nl_fn_12(void);

static uint8_t nl_fn_11(const uint8_t nl_local_3)
{
    (void)nl_local_3;
    const uint8_t nl_int_4_0 = nl_local_3;
    const uint8_t nl_int_4_1 = 2;
    const uint8_t nl_binary_4 = (uint8_t)((uintmax_t)nl_int_4_0 / (uintmax_t)nl_int_4_1);
    return nl_binary_4;
}

static uint8_t nl_fn_10(const uint8_t nl_local_1)
{
    (void)nl_local_1;
    const size_t nl_binary_4 = ((size_t)UINTMAX_C(40)) + ((size_t)UINTMAX_C(2));
    const uint8_t nl_local_2 = (uint8_t)nl_binary_4;
    (void)nl_local_2;
    const uint8_t nl_actual_8_0 = nl_local_1;
    const uint8_t nl_call_8 = nl_fn_11(nl_actual_8_0);
    nl_type_10 nl_result_10 = {.tag = 2, .variant_2 = nl_call_8};
    const nl_type_10 nl_matched_1_11 = nl_result_10;
    uint8_t nl_match_value_1_11;
    switch (nl_matched_1_11.tag) {
    case 1: {
        nl_match_value_1_11 = 0;
        break;
    }
    case 2: {
        const uint8_t nl_local_4 = nl_matched_1_11.variant_2;
        (void)nl_local_4;
        const uint8_t nl_int_4_0 = nl_local_4;
        const uint8_t nl_int_4_1 = nl_local_2;
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 < (uintmax_t)nl_int_4_1);
        uint8_t nl_if_value_2_5;
        if (nl_binary_4) {
            nl_if_value_2_5 = nl_local_4;
        } else {
            nl_if_value_2_5 = nl_local_2;
        }
        nl_match_value_1_11 = nl_if_value_2_5;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_11;
}

static void nl_fn_12(void)
{
    const uint8_t nl_actual_2_0 = 40;
    const uint8_t nl_call_2 = nl_fn_10(nl_actual_2_0);
    const uint8_t nl_local_4 = nl_call_2;
    (void)nl_local_4;
    const uint8_t nl_int_8_0 = nl_local_4;
    const uint8_t nl_int_8_1 = 20;
    const _Bool nl_binary_8 = (_Bool)((uintmax_t)nl_int_8_0 == (uintmax_t)nl_int_8_1);
    if (!(nl_binary_8)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_12();
    return 0;
}
