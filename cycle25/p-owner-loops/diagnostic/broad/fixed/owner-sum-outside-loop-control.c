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
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

typedef struct { uint8_t tag; union { uint8_t variant_1; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_1) == 1 && sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1, "NewLang payload target layout");
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    nl_type_10 nl_result_3 = {.tag = 1, .variant_1 = 0};
    const nl_type_10 nl_local_1 = nl_result_3;
    (void)nl_local_1;
    size_t nl_loop_value_7;
    size_t nl_loop_carry_7 = ((size_t)UINTMAX_C(0));
    for (;;) {
        const size_t nl_local_2 = nl_loop_carry_7;
        (void)nl_local_2;
        const _Bool nl_binary_4 = nl_local_2 < ((size_t)UINTMAX_C(3));
        if (nl_binary_4) {
            const size_t nl_int_4_0 = nl_local_2;
            const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
            const size_t nl_loop_next_5_0 = nl_binary_4;
            nl_loop_carry_7 = nl_loop_next_5_0;
            continue;
        } else {
            nl_loop_value_7 = nl_local_2;
            break;
        }
    }
    const size_t nl_local_2 = nl_loop_value_7;
    (void)nl_local_2;
    const _Bool nl_binary_12 = nl_local_2 == ((size_t)UINTMAX_C(3));
    if (!(nl_binary_12)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_10 nl_matched_1_16 = nl_local_1;
    switch (nl_matched_1_16.tag) {
    case 1: {
        const uint8_t nl_local_3 = nl_matched_1_16.variant_1;
        (void)nl_local_3;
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
