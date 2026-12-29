#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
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
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    nl_type_10 nl_result_3 = {.tag = 1, .variant_1 = 1};
    const nl_type_10 nl_local_1 = nl_result_3;
    (void)nl_local_1;
    nl_type_10 nl_loop_value_7;
    nl_type_10 nl_loop_carry_7 = nl_local_1;
    for (;;) {
        const nl_type_10 nl_local_2 = nl_loop_carry_7;
        (void)nl_local_2;
        nl_loop_value_7 = nl_local_2;
        break;
    }
    const nl_type_10 nl_local_2 = nl_loop_value_7;
    (void)nl_local_2;
    const nl_type_10 nl_matched_1_11 = nl_local_2;
    uint8_t nl_match_value_1_11;
    switch (nl_matched_1_11.tag) {
    case 1: {
        const uint8_t nl_local_3 = nl_matched_1_11.variant_1;
        (void)nl_local_3;
        nl_match_value_1_11 = nl_local_3;
        break;
    }
    case 2: {
        nl_match_value_1_11 = 0;
        break;
    }
    default: abort();
    }
    const uint8_t nl_local_3 = nl_match_value_1_11;
    (void)nl_local_3;
    const uint8_t nl_int_16_0 = nl_local_3;
    const uint8_t nl_int_16_1 = 1;
    const _Bool nl_binary_16 = (_Bool)((uintmax_t)nl_int_16_0 == (uintmax_t)nl_int_16_1);
    if (!(nl_binary_16)) {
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
