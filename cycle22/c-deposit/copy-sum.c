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
typedef struct { uint8_t f0; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 1 && _Alignof(nl_type_11) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { nl_type_11 variant_2; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_2) == 1 && sizeof(nl_type_11) == 1 && _Alignof(nl_type_11) == 1, "NewLang payload target layout");
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    const uint8_t nl_member_4 = 1;
    const nl_type_11 nl_product_2 = { .f0 = nl_member_4, };
    nl_type_10 nl_result_5 = {.tag = 2, .variant_2 = nl_product_2};
    const nl_type_10 nl_local_1 = nl_result_5;
    (void)nl_local_1;
    const nl_type_10 nl_matched_1_9 = nl_local_1;
    switch (nl_matched_1_9.tag) {
    case 1: {
        if (!(((_Bool)0))) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        break;
    }
    case 2: {
        const nl_type_11 nl_local_2 = nl_matched_1_9.variant_2;
        (void)nl_local_2;
        const nl_type_11 nl_pattern_3 = nl_local_2;
        const uint8_t nl_local_3 = nl_pattern_3.f0;
        (void)nl_local_3;
        const uint8_t nl_int_7_0 = nl_local_3;
        const uint8_t nl_int_7_1 = 1;
        const _Bool nl_binary_7 = (_Bool)((uintmax_t)nl_int_7_0 == (uintmax_t)nl_int_7_1);
        if (!(nl_binary_7)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        break;
    }
    default: abort();
    }
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
