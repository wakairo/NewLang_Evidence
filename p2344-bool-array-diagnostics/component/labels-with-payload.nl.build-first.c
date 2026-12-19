#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
typedef struct { uint8_t tag; union { uint8_t variant_1; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_1) == 1 && sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1, "NewLang payload target layout");
static uint8_t nl_fn_11(const nl_type_10 nl_local_1);
static void nl_fn_10(void);

static uint8_t nl_fn_11(const nl_type_10 nl_local_1)
{
    (void)nl_local_1;
    const nl_type_10 nl_matched_1_3 = nl_local_1;
    uint8_t nl_match_value_1_3;
    switch (nl_matched_1_3.tag) {
    case 1: {
        const uint8_t nl_local_2 = nl_matched_1_3.variant_1;
        (void)nl_local_2;
        nl_match_value_1_3 = nl_local_2;
        break;
    }
    case 2: {
        nl_match_value_1_3 = 11;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_3;
}

static void nl_fn_10(void)
{
    nl_type_10 nl_result_4 = {.tag = 1, .variant_1 = 42};
    const nl_type_10 nl_actual_2_0 = nl_result_4;
    const uint8_t nl_call_2 = nl_fn_11(nl_actual_2_0);
    const uint8_t nl_local_2 = nl_call_2;
    (void)nl_local_2;
    nl_type_10 nl_result_8 = {.tag = 2};
    const nl_type_10 nl_actual_7_0 = nl_result_8;
    const uint8_t nl_call_7 = nl_fn_11(nl_actual_7_0);
    const uint8_t nl_local_4 = nl_call_7;
    (void)nl_local_4;
    const uint8_t nl_int_13_0 = nl_local_2;
    const uint8_t nl_int_13_1 = 42;
    const _Bool nl_binary_13 = (_Bool)((uintmax_t)nl_int_13_0 == (uintmax_t)nl_int_13_1);
    if (!(nl_binary_13)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_18_0 = nl_local_4;
    const uint8_t nl_int_18_1 = 11;
    const _Bool nl_binary_18 = (_Bool)((uintmax_t)nl_int_18_0 == (uintmax_t)nl_int_18_1);
    if (!(nl_binary_18)) {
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
